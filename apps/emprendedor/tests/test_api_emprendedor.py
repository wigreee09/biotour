"""API del emprendedor: casos de prueba de la sección 17."""
import io
from datetime import timedelta

import pytest
from django.core.files.uploadedfile import SimpleUploadedFile
from PIL import Image
from rest_framework.test import APIClient

from apps.catalogo.models import Disponibilidad
from apps.emprendedor.models import SolicitudCambio
from apps.integraciones.models import CalendarioIcs
from apps.reservas.models import Reserva

pytestmark = pytest.mark.django_db
E = "/api/reservas/v1/emprendedor"


@pytest.fixture
def pendiente(cliente_viajero, otro_viajero, solicitud):
    otro = APIClient()
    otro.force_authenticate(otro_viajero)

    def _crear(como_otro=False, **kw):
        c = otro if como_otro else cliente_viajero
        r = c.post("/api/reservas/v1/reservas/", solicitud(**kw), format="json")
        assert r.status_code == 201, r.data
        return r.data["id"]
    return _crear


def test_solo_emprendedor(cliente_viajero, cliente):
    assert cliente_viajero.get(f"{E}/solicitudes/").status_code == 403
    assert cliente.get(f"{E}/solicitudes/").status_code == 401


def test_bandeja_y_detalle(cliente_emprendedor, pendiente):
    rid = pendiente()
    r = cliente_emprendedor.get(f"{E}/solicitudes/?vista=pendientes")
    assert [s["id"] for s in r.data] == [rid]
    assert r.data[0]["total_estimado"] == 83000 and r.data[0]["atrasada"] is False


def test_aceptar_rechaza_cruzadas_y_bloquea_dias(cliente_emprendedor, pendiente, sitio):
    a = pendiente(inicio_en=10, noches=2)
    b = pendiente(como_otro=True, inicio_en=11, noches=2)  # se cruza con a
    c = pendiente(inicio_en=20, noches=1)  # no se cruza
    r = cliente_emprendedor.post(f"{E}/solicitudes/{a}/aceptar/")
    assert r.status_code == 200, r.data
    assert r.data["estado"] == "ACEPTADA" and r.data["rechazadas_automaticamente"] == 1
    assert Reserva.objects.get(pk=b).estado == "RECHAZADA"
    assert Reserva.objects.get(pk=c).estado == "PENDIENTE"
    assert Disponibilidad.objects.filter(modalidad=sitio, estado="RESERVADA").count() == 2


def test_cp02_no_se_acepta_dos_veces(cliente_emprendedor, pendiente):
    a = pendiente()
    assert cliente_emprendedor.post(f"{E}/solicitudes/{a}/aceptar/").status_code == 200
    assert cliente_emprendedor.post(f"{E}/solicitudes/{a}/aceptar/").status_code == 409


def test_rechazar_exige_motivo(cliente_emprendedor, pendiente):
    a = pendiente()
    r = cliente_emprendedor.post(f"{E}/solicitudes/{a}/rechazar/", {}, format="json")
    assert r.status_code == 400 and "motivo" in r.data["detalle"]
    r = cliente_emprendedor.post(f"{E}/solicitudes/{a}/rechazar/", {"motivo": "Mantención"},
                                 format="json")
    assert r.data["estado"] == "RECHAZADA" and r.data["motivo_rechazo"] == "Mantención"


def test_cp25_ajeno_responde_404(pendiente, otro_emprendedor):
    a = pendiente()
    c = APIClient()
    c.force_authenticate(otro_emprendedor)
    assert c.get(f"{E}/solicitudes/{a}/").status_code == 404
    assert c.post(f"{E}/solicitudes/{a}/aceptar/").status_code == 404
    assert Reserva.objects.get(pk=a).estado == "PENDIENTE"


def test_cancelacion_prestador_devuelve_100_y_libera(cliente_emprendedor, pendiente, sitio):
    a = pendiente()
    cliente_emprendedor.post(f"{E}/solicitudes/{a}/aceptar/")
    cliente_emprendedor.post(f"{E}/reservas/{a}/pago-recibido/")
    r = cliente_emprendedor.post(f"{E}/reservas/{a}/cancelar/", {"motivo": "Temporal"},
                                 format="json")
    assert r.status_code == 200, r.data
    assert r.data["porcentaje_devolucion"] == 100 and r.data["estado_reembolso"] == "PENDIENTE"
    assert not Disponibilidad.objects.filter(modalidad=sitio).exists()
    r = cliente_emprendedor.post(f"{E}/reservas/{a}/reembolso-realizado/")
    assert r.data["estado_reembolso"] == "REALIZADO"


def test_cp08_calendario_bloqueo(cliente_emprendedor, pendiente, sitio, hoy):
    a = pendiente(inicio_en=10, noches=1)
    cliente_emprendedor.post(f"{E}/solicitudes/{a}/aceptar/")
    reservado = (hoy + timedelta(days=10)).isoformat()
    libre = (hoy + timedelta(days=30)).isoformat()
    url = f"{E}/modalidades/{sitio.id}/calendario/"
    assert cliente_emprendedor.post(url + "bloquear/", {"fechas": [reservado]},
                                    format="json").status_code == 409
    r = cliente_emprendedor.post(url + "bloquear/", {"fechas": [libre]}, format="json")
    assert r.data["bloqueados"] == 1
    pasado = (hoy - timedelta(days=1)).isoformat()
    assert cliente_emprendedor.post(url + "bloquear/", {"fechas": [pasado]},
                                    format="json").status_code == 400
    mes = (hoy + timedelta(days=30)).strftime("%Y-%m")
    dias = {d["fecha"].isoformat(): d for d in cliente_emprendedor.get(
        f"{url}?mes={mes}").data["dias"]}
    assert dias[libre]["estado"] == "BLOQUEADA"
    r = cliente_emprendedor.post(url + "habilitar/", {"fechas": [libre]}, format="json")
    assert r.data["habilitados"] == 1


def test_cp12_edicion_directa_y_campos_protegidos(cliente_emprendedor, camping):
    url = f"{E}/emprendimientos/{camping.id}/"
    r = cliente_emprendedor.patch(url, {"nombre": "Otro"}, format="json")
    assert r.status_code == 400 and "nombre" in r.data["detalle"]
    r = cliente_emprendedor.patch(url, {"politica_cancelacion": "FLEXIBLE",
                                        "normas": "Sin ruido"}, format="json")
    assert r.status_code == 200 and r.data["politica"]["codigo"] == "FLEXIBLE"
    assert r.data["direccion_exacta"] == "Camino secreto km 3"  # el dueño sí la ve


def test_politica_no_cambia_reservas_existentes(cliente_emprendedor, pendiente, camping):
    a = pendiente()
    cliente_emprendedor.patch(f"{E}/emprendimientos/{camping.id}/",
                              {"politica_cancelacion": "ESTRICTA"}, format="json")
    assert Reserva.objects.get(pk=a).politica_cancelacion == "MODERADA"


def test_modalidad_crud_y_proteccion(cliente_emprendedor, camping, sitio, pendiente):
    url = f"{E}/emprendimientos/{camping.id}/modalidades/"
    r = cliente_emprendedor.post(url, {"nombre": "Domo", "precio": 40000,
                                       "tipo_precio": "POR_NOCHE", "capacidad_minima": 3,
                                       "capacidad_maxima": 2}, format="json")
    assert r.status_code == 400 and "capacidad_minima" in r.data["detalle"]
    r = cliente_emprendedor.post(url, {"nombre": "Domo", "precio": 40000,
                                       "tipo_precio": "POR_NOCHE", "capacidad_maxima": 2},
                                 format="json")
    assert r.status_code == 201
    camping.refresh_from_db()
    assert camping.precio_desde == 12000
    pendiente()
    assert cliente_emprendedor.delete(f"{url}{sitio.id}/").status_code == 409
    assert cliente_emprendedor.delete(f"{url}{r.data['id']}/").status_code == 204


def test_adicional_por_unidad_exige_maximo(cliente_emprendedor, camping, sitio):
    url = f"{E}/emprendimientos/{camping.id}/adicionales/"
    datos = {"nombre": "Leña", "precio": 3000, "tipo_cobro": "POR_UNIDAD",
             "modalidades": [sitio.id]}
    assert cliente_emprendedor.post(url, datos, format="json").status_code == 400
    r = cliente_emprendedor.post(url, {**datos, "cantidad_maxima": 5}, format="json")
    assert r.status_code == 201 and r.data["modalidades"] == [sitio.id]


def test_cp26_ics_sin_datos_sensibles_y_regenerable(cliente_emprendedor, pendiente, camping,
                                                    cliente):
    a = pendiente()
    cliente_emprendedor.post(f"{E}/solicitudes/{a}/aceptar/")
    url = cliente_emprendedor.get(f"{E}/emprendimientos/{camping.id}/calendario-ics/").data["url"]
    ruta = url.split("testserver")[1]
    r = cliente.get(ruta)
    cuerpo = r.content.decode()
    assert r.status_code == 200 and "BEGIN:VCALENDAR" in cuerpo
    assert "Alex V." in cuerpo and "v@test.cl" not in cuerpo
    cliente_emprendedor.post(f"{E}/emprendimientos/{camping.id}/calendario-ics/regenerar/")
    assert cliente.get(ruta).status_code == 404
    nuevo = CalendarioIcs.objects.get(emprendimiento=camping).token
    assert cliente.get(f"/api/reservas/v1/calendario/{nuevo}.ics").status_code == 200


def test_propuesta_de_cambio_queda_pendiente(cliente_emprendedor, camping):
    r = cliente_emprendedor.post(f"{E}/cambios/", {
        "emprendimiento_id": camping.id, "tipo": "DATOS_BANCARIOS",
        "datos_nuevos": {"numero_cuenta": "999"}}, format="json")
    assert r.status_code == 201
    s = SolicitudCambio.objects.get(emprendimiento=camping)
    assert s.estado == "PENDIENTE" and s.datos_nuevos["numero_cuenta"] != "999"  # cifrado
    lista = cliente_emprendedor.get(f"{E}/cambios/").data
    assert lista[0]["datos_nuevos"] == {"numero_cuenta": "••••"}


def _imagen(formato="PNG"):
    buf = io.BytesIO()
    Image.new("RGB", (10, 10), "green").save(buf, formato)
    return buf.getvalue()


def test_cp13_foto_valida_tipo_real(cliente_emprendedor, camping, settings, tmp_path):
    settings.MEDIA_ROOT = tmp_path
    falso = SimpleUploadedFile("x.jpg", b"no soy imagen", content_type="image/jpeg")
    r = cliente_emprendedor.post(f"{E}/cambios/fotografia/", {
        "emprendimiento_id": camping.id, "imagen": falso}, format="multipart")
    assert r.status_code == 400 and "imagen" in r.data["detalle"]
    buena = SimpleUploadedFile("x.png", _imagen(), content_type="image/png")
    r = cliente_emprendedor.post(f"{E}/cambios/fotografia/", {
        "emprendimiento_id": camping.id, "imagen": buena, "texto_alternativo": "Río"},
        format="multipart")
    assert r.status_code == 201


def test_resumen(cliente_emprendedor, pendiente):
    pendiente()
    r = cliente_emprendedor.get(f"{E}/resumen/")
    assert r.status_code == 200 and r.data["pendientes"] == 1
    assert r.data["emprendimientos"][0]["nombre"] == "Camping Ribera"
