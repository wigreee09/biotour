"""Panel de BioTour: cambios que proponen los prestadores desde React."""
import io

import pytest
from django.contrib import admin
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import Client
from PIL import Image

from apps.cuentas.models import Usuario
from apps.emprendedor.models import SolicitudCambio

pytestmark = pytest.mark.django_db
E = "/api/reservas/v1/emprendedor"


@pytest.fixture
def panel(db):
    c = Client()
    c.force_login(Usuario.objects.create_superuser("jefa@test.cl", "Jefa", "Clave.Segura.2026"))
    return c


def proponer(cliente, emp, tipo, datos):
    r = cliente.post(f"{E}/cambios/", {"emprendimiento_id": emp.pk, "tipo": tipo, "datos_nuevos": datos},
                     format="json")
    assert r.status_code == 201, r.data
    return SolicitudCambio.objects.get(estado="PENDIENTE")


def test_aprobar_aplica_la_informacion(cliente_emprendedor, camping, panel):
    s = proponer(cliente_emprendedor, camping, "INFORMACION_PUBLICA",
                 {"nombre": "Camping Nuevo", "comuna": "ANTUCO"})
    pantalla = panel.get("/panel/cambios/").content.decode()
    assert "Camping Nuevo" in pantalla and "Antuco" in pantalla
    panel.post(f"/panel/cambios/{s.pk}/resolver/", {"accion": "aprobar"})
    camping.refresh_from_db()
    assert camping.nombre == "Camping Nuevo" and camping.comuna.codigo == "ANTUCO"


def test_rechazar_exige_motivo_y_no_cambia_nada(cliente_emprendedor, camping, panel):
    s = proponer(cliente_emprendedor, camping, "INFORMACION_PUBLICA", {"nombre": "Otro"})
    panel.post(f"/panel/cambios/{s.pk}/resolver/", {"accion": "rechazar", "motivo": ""})
    s.refresh_from_db()
    assert s.estado == "PENDIENTE"
    panel.post(f"/panel/cambios/{s.pk}/resolver/", {"accion": "rechazar", "motivo": "Nombre incompleto"})
    s.refresh_from_db()
    camping.refresh_from_db()
    assert s.estado == "RECHAZADA" and camping.nombre == "Camping Ribera"


def test_biotour_no_ve_los_datos_bancarios(cliente_emprendedor, emprendedor, camping, panel):
    s = proponer(cliente_emprendedor, camping, "DATOS_BANCARIOS", {"numero_cuenta": "987654321", "banco": "Banco X"})
    pantalla = panel.get("/panel/cambios/").content.decode()
    assert "Número de cuenta" in pantalla and "987654321" not in pantalla and "Banco X" not in pantalla
    panel.post(f"/panel/cambios/{s.pk}/resolver/", {"accion": "aprobar"})
    emprendedor.perfil_emprendedor.refresh_from_db()
    assert emprendedor.perfil_emprendedor.numero_cuenta == "987654321"  # queda cifrado en la base


def test_foto_aprobada_se_publica(cliente_emprendedor, camping, panel, settings, tmp_path):
    settings.MEDIA_ROOT = tmp_path
    imagen = io.BytesIO()
    Image.new("RGB", (40, 30), "green").save(imagen, "PNG")
    r = cliente_emprendedor.post(f"{E}/cambios/fotografia/", {
        "emprendimiento_id": camping.pk, "texto_alternativo": "Río",
        "imagen": SimpleUploadedFile("rio.png", imagen.getvalue(), "image/png")})
    assert r.status_code == 201, r.data
    s = SolicitudCambio.objects.get(tipo="FOTOGRAFIA")
    assert not camping.medios.exists()
    panel.post(f"/panel/cambios/{s.pk}/resolver/", {"accion": "aprobar"})
    foto = camping.medios.get()
    assert foto.es_portada and foto.texto_alternativo == "Río"


def test_solo_el_administrador_entra(cliente_emprendedor, emprendedor):
    c = Client()
    assert c.get("/panel/cambios/").status_code == 302
    c.force_login(emprendedor)
    assert c.get("/panel/cambios/").status_code == 403


def test_el_admin_de_django_no_muestra_reservas_ni_cuentas_bancarias():
    visibles = {modelo._meta.db_table for modelo in admin.site._registry}
    assert not visibles & {"reserva", "reserva_adicional", "perfil_emprendedor", "evaluacion", "solicitud_cambio",
                           "calendario_ics", "notificacion"}
