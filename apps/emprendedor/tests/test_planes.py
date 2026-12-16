"""Planes del emprendedor y solicitud de cambio de plan."""
from datetime import timedelta

import pytest
from django.utils import timezone

from apps.afiliacion.models import Plan
from apps.emprendedor.models import SolicitudCambio
from apps.membresias.models import Suscripcion

pytestmark = pytest.mark.django_db
E = "/api/reservas/v1/emprendedor"


@pytest.fixture
def planes(db):
    # Los tres planes los crea la migración del Portal.
    Plan.objects.filter(codigo="P1").update(
        descripcion="Visible", beneficios="Perfil completo: fotos\nSin comisión: 0 %")
    return list(Plan.objects.order_by("orden"))


@pytest.fixture
def suscrito(camping, planes):
    hoy = timezone.localdate()
    return Suscripcion.objects.create(emprendimiento=camping, plan=planes[0],
                                      estado="ACTIVA", precio_acordado=24990,
                                      fecha_activacion=hoy, fecha_fin_prueba=hoy,
                                      proximo_vencimiento=hoy + timedelta(days=30))


def test_lista_tres_planes_con_actual(cliente_emprendedor, suscrito, planes):
    r = cliente_emprendedor.get(f"{E}/planes/")
    assert [p["nombre"] for p in r.data["planes"]] == [p.nombre for p in planes]
    assert r.data["planes"][0]["es_actual"] is True
    assert r.data["planes"][0]["beneficios"][0] == {"titulo": "Perfil completo",
                                                    "detalle": "Fotos"}
    assert r.data["planes"][2]["a_convenir"] is True
    assert r.data["solicitud_pendiente"] is None


def test_solicitar_cambio_queda_pendiente_y_no_cambia_el_plan(cliente_emprendedor, suscrito,
                                                              planes):
    r = cliente_emprendedor.post(f"{E}/suscripcion/cambiar-plan/",
                                 {"plan_id": planes[1].id, "comentario": "Quiero videos"},
                                 format="json")
    assert r.status_code == 201 and r.data["solicitud_pendiente"]["plan"] == "Impulso BioTour"
    suscrito.refresh_from_db()
    assert suscrito.plan_id == planes[0].id  # lo aplica el admin al registrar el pago
    s = SolicitudCambio.objects.get(tipo="CAMBIO_PLAN")
    assert s.datos_actuales["plan"] == "Presencia Digital"
    # una nueva solicitud reemplaza a la anterior
    cliente_emprendedor.post(f"{E}/suscripcion/cambiar-plan/", {"plan_id": planes[2].id},
                             format="json")
    assert SolicitudCambio.objects.filter(tipo="CAMBIO_PLAN", estado="PENDIENTE").count() == 1
    assert cliente_emprendedor.delete(f"{E}/suscripcion/cambiar-plan/").status_code == 204
    assert cliente_emprendedor.get(f"{E}/planes/").data["solicitud_pendiente"] is None


def test_no_se_puede_pedir_el_mismo_plan_ni_uno_inexistente(cliente_emprendedor, suscrito,
                                                            planes):
    r = cliente_emprendedor.post(f"{E}/suscripcion/cambiar-plan/", {"plan_id": planes[0].id},
                                 format="json")
    assert r.status_code == 400 and "plan_id" in r.data["detalle"]
    r = cliente_emprendedor.post(f"{E}/suscripcion/cambiar-plan/", {"plan_id": 9999},
                                 format="json")
    assert r.status_code == 400


def test_sin_suscripcion_puede_solicitar_plan(cliente_emprendedor, planes):
    assert cliente_emprendedor.get(f"{E}/suscripcion/").data is None
    r = cliente_emprendedor.post(f"{E}/suscripcion/cambiar-plan/", {"plan_id": planes[0].id},
                                 format="json")
    assert r.status_code == 201


def test_no_renovar_y_retomar(cliente_emprendedor, suscrito):
    r = cliente_emprendedor.post(f"{E}/suscripcion/no-renovar/")
    assert r.data["renovacion_automatica"] is False
    r = cliente_emprendedor.post(f"{E}/suscripcion/renovar/")
    assert r.data["renovacion_automatica"] is True
    suscrito.refresh_from_db()
    assert suscrito.cancelacion_solicitada_en is None


def test_viajero_no_ve_planes(cliente_viajero):
    assert cliente_viajero.get(f"{E}/planes/").status_code == 403
