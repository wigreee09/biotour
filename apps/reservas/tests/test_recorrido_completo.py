"""Recorrido completo del sistema unido: Portal -> React -> prestador -> evaluación -> panel de BioTour."""
from datetime import timedelta

import pytest
from django.utils import timezone

from apps.calidad.models import Resena
from apps.comun.models import Notificacion
from apps.cuentas.models import Usuario
from apps.reservas.models import Reserva
from apps.usuarios.tests.test_puente_sesion import API, CLAVE, abrir_react, bearer, ingresar

pytestmark = pytest.mark.django_db
JSON = {"content_type": "application/json"}


def test_de_la_ficha_a_la_resena_publicada(viajero, emprendedor, camping, sitio, solicitud,
                                           django_capture_on_commit_callbacks):
    from apps.afiliacion.models import Plan
    from apps.membresias.servicios import iniciar_prueba_gratis
    iniciar_prueba_gratis(camping, Plan.objects.get(codigo="P1"))

    # 1. La ficha pública del Portal ofrece "Reservar" para esa modalidad y abre React.
    navegador = ingresar("v@test.cl")
    ficha = navegador.get(f"/emprendimientos/{camping.pk}/")
    enlace = f"/app/emprendimientos/{camping.pk}?modalidad={sitio.pk}"
    assert enlace in ficha.content.decode()
    assert navegador.get(enlace).status_code == 200

    # 2. Entra a React con la misma sesión y solicita la reserva.
    sesion = abrir_react(navegador)
    r = navegador.post(f"{API}/reservas/", solicitud(), **JSON, **bearer(sesion))
    assert r.status_code == 201, r.content
    reserva = Reserva.objects.get(pk=r.json()["id"])
    assert reserva.estado == "PENDIENTE"

    # 3. El prestador también entra una sola vez y la acepta.
    prestador = ingresar("emp@test.cl")
    suya = abrir_react(prestador)
    r = prestador.post(f"{API}/emprendedor/solicitudes/{reserva.pk}/aceptar/", {}, **JSON, **bearer(suya))
    assert r.status_code == 200, r.content
    reserva.refresh_from_db()
    assert reserva.estado == "ACEPTADA"

    # 4. Pasa la estadía y el viajero la evalúa.
    hoy = timezone.localdate()
    Reserva.objects.filter(pk=reserva.pk).update(fecha_inicio=hoy - timedelta(days=4),
                                                 fecha_fin=hoy - timedelta(days=2))
    with django_capture_on_commit_callbacks(execute=True):  # los avisos salen al confirmar la transacción
        r = navegador.post(f"{API}/reservas/{reserva.pk}/evaluacion/",
                           {"calificacion_general": 5, "comentario": "Lugar hermoso."}, **JSON, **bearer(sesion))
    assert r.status_code == 201, r.content

    # 5. La reseña llega a la moderación del panel; BioTour no ve el código de la reserva.
    Usuario.objects.create_superuser("jefa@test.cl", "Jefa", CLAVE)
    panel = ingresar("jefa@test.cl")
    pantalla = panel.get("/panel/resenas/").content.decode()
    assert "Lugar hermoso." in pantalla and reserva.codigo not in pantalla
    avisos = Notificacion.objects.filter(destinatario_rol="ADMIN")
    assert avisos.exists() and not any(reserva.codigo in f"{a.titulo} {a.mensaje}" for a in avisos)

    # 6. Al publicarla aparece en las dos partes y se calcula la calificación una sola vez.
    resena = Resena.objects.get(id_reserva_externa=reserva.codigo)
    r = panel.post(f"/panel/resenas/{resena.pk}/moderar/",
                   {"accion": "publicar", "csrfmiddlewaretoken": panel.cookies["csrftoken"].value})
    assert r.status_code == 302
    reserva.evaluacion.refresh_from_db()
    camping.refresh_from_db()
    assert reserva.evaluacion.estado_moderacion == "PUBLICADA" and camping.total_resenas == 1
    assert "Lugar hermoso." in navegador.get(f"/emprendimientos/{camping.pk}/").content.decode()
    publicas = navegador.get(f"{API}/emprendimientos/{camping.pk}/evaluaciones/", **bearer(sesion)).json()
    assert publicas["results"][0]["comentario"] == "Lugar hermoso."
