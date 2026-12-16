"""Los datos demo son coherentes; notificaciones y bitácora se guardan en MySQL."""
import pytest
from django.core.management import call_command

from apps.catalogo.models import Emprendimiento
from apps.reservas.models import Reserva


@pytest.mark.django_db
def test_cargar_datos_demo(settings, tmp_path):
    settings.DEMO_PASSWORD = "Clave.Demo.123"
    settings.MEDIA_ROOT = tmp_path
    call_command("cargar_datos_demo")
    assert Emprendimiento.objects.filter(estado="PUBLICADO").count() == 6  # 3 de Reservas + 3 del Portal
    camping = Emprendimiento.objects.get(nombre="Camping Ribera del Biobío")
    assert camping.estado_permanencia == "NUEVO" and camping.precio_desde == 12000
    estados = set(Reserva.objects.values_list("estado", flat=True))
    assert estados == {"PENDIENTE", "ACEPTADA", "RECHAZADA", "CANCELADA_VIAJERO",
                       "CANCELADA_PRESTADOR"}
    call_command("cargar_datos_demo", "--borrar")  # se puede recargar
    assert Emprendimiento.objects.count() == 6


@pytest.mark.django_db
def test_notificacion_y_bitacora_en_mysql():
    from apps.comun.actividad import registrar
    from apps.comun.models import Notificacion, RegistroActividad
    from apps.comun.notificaciones import notificar

    n = notificar("nueva_solicitud", "Nueva solicitud", "Tienes una solicitud",
                  destinatario_rol="ADMIN", enlace="/emprendedor/solicitudes")
    assert Notificacion.objects.filter(pk=n.pk, leida=False).exists()
    registrar(None, "prueba.accion", "reserva", 1, {"x": 1})
    assert RegistroActividad.objects.filter(accion="prueba.accion", entidad_id=1).exists()
