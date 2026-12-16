"""API del viajero: casos de prueba de la sección 17."""
from datetime import timedelta

import pytest

from apps.calificaciones.models import Evaluacion
from apps.catalogo.models import Disponibilidad
from apps.reservas.models import Reserva

pytestmark = pytest.mark.django_db


def test_cp10_total_lo_calcula_el_backend(cliente_viajero, solicitud):
    r = cliente_viajero.post("/api/reservas/v1/reservas/", solicitud(total_estimado=1), format="json")
    assert r.status_code == 201, r.data
    assert r.data["total_estimado"] == 83000
    assert r.data["estado"] == "PENDIENTE"
    assert r.data["datos_privados"] is None  # CP-21: pendiente no revela datos


def test_cp09_validaciones_por_campo(cliente_viajero, solicitud, hoy):
    datos = solicitud(personas=9)
    datos["fecha_inicio"] = (hoy - timedelta(days=1)).isoformat()
    datos["fecha_fin"] = (hoy - timedelta(days=2)).isoformat()
    r = cliente_viajero.post("/api/reservas/v1/reservas/", datos, format="json")
    assert r.status_code == 400
    assert {"fecha_inicio", "fecha_fin", "cantidad_personas"} <= set(r.data["detalle"])


def test_cp09_adicional_no_compatible(cliente_viajero, solicitud, camping):
    from apps.catalogo.models import ServicioAdicional

    otro = ServicioAdicional.objects.create(emprendimiento=camping, nombre="Kayak", precio=1000,
                                            tipo_cobro="POR_RESERVA")  # sin modalidades
    r = cliente_viajero.post("/api/reservas/v1/reservas/", solicitud(
        adicionales=[{"id": otro.id, "cantidad": 1}]), format="json")
    assert r.status_code == 400 and "adicionales" in r.data["detalle"]


def test_debe_aceptar_politica(cliente_viajero, solicitud):
    r = cliente_viajero.post("/api/reservas/v1/reservas/",
                             solicitud(acepta_politica_cancelacion=False), format="json")
    assert r.status_code == 400


def test_fechas_ocupadas_409(cliente_viajero, solicitud, sitio, hoy):
    Disponibilidad.objects.create(modalidad=sitio, fecha=hoy + timedelta(days=11),
                                  estado="BLOQUEADA")
    r = cliente_viajero.post("/api/reservas/v1/reservas/", solicitud(), format="json")
    assert r.status_code == 409


def test_solicitud_duplicada_409(cliente_viajero, solicitud):
    assert cliente_viajero.post("/api/reservas/v1/reservas/", solicitud(), format="json").status_code == 201
    assert cliente_viajero.post("/api/reservas/v1/reservas/", solicitud(), format="json").status_code == 409


def test_cp22_revela_datos_solo_al_duenio_aceptada(cliente_viajero, solicitud, otro_viajero):
    from rest_framework.test import APIClient

    rid = cliente_viajero.post("/api/reservas/v1/reservas/", solicitud(), format="json").data["id"]
    Reserva.objects.filter(pk=rid).update(estado="ACEPTADA")
    r = cliente_viajero.get(f"/api/reservas/v1/reservas/{rid}/")
    assert r.data["datos_privados"]["direccion_exacta"] == "Camino secreto km 3"
    assert r.data["datos_privados"]["datos_bancarios"]["numero_cuenta"] == "555"
    ajeno = APIClient()
    ajeno.force_authenticate(otro_viajero)
    assert ajeno.get(f"/api/reservas/v1/reservas/{rid}/").status_code == 404


def test_cp02_emprendedor_no_usa_rutas_de_viajero(emprendedor, solicitud):
    from rest_framework.test import APIClient

    c = APIClient()
    c.force_authenticate(emprendedor)
    assert c.post("/api/reservas/v1/reservas/", solicitud(), format="json").status_code == 403
    assert c.get("/api/reservas/v1/reservas/mias/").status_code == 403


def test_cancelar_pendiente_y_cp17_doble_cancelacion(cliente_viajero, solicitud):
    rid = cliente_viajero.post("/api/reservas/v1/reservas/", solicitud(), format="json").data["id"]
    r = cliente_viajero.post(f"/api/reservas/v1/reservas/{rid}/cancelar/")
    assert r.status_code == 200 and r.data["estado"] == "CANCELADA_VIAJERO"
    assert cliente_viajero.post(f"/api/reservas/v1/reservas/{rid}/cancelar/").status_code == 409


def test_cancelar_aceptada_libera_dias_y_calcula_devolucion(cliente_viajero, solicitud, sitio):
    rid = cliente_viajero.post("/api/reservas/v1/reservas/", solicitud(inicio_en=3),
                               format="json").data["id"]
    reserva = Reserva.objects.get(pk=rid)
    reserva.estado, reserva.pago_recibido = "ACEPTADA", True
    reserva.save()
    Disponibilidad.objects.create(modalidad=sitio, fecha=reserva.fecha_inicio,
                                  estado="RESERVADA", reserva=reserva, origen="RESERVA")
    sim = cliente_viajero.get(f"/api/reservas/v1/reservas/{rid}/cancelacion/").data
    assert sim["porcentaje_devolucion"] == 50  # MODERADA, inicio en 3 días (CP-24)
    r = cliente_viajero.post(f"/api/reservas/v1/reservas/{rid}/cancelar/")
    assert r.data["porcentaje_devolucion"] == 50 and r.data["estado_reembolso"] == "PENDIENTE"
    assert not Disponibilidad.objects.filter(reserva_id=rid).exists()


def _finalizada(viajero, sitio, hoy, dias_atras=2):
    fin = hoy - timedelta(days=dias_atras)
    return Reserva.objects.create(
        viajero=viajero, modalidad=sitio, fecha_inicio=fin - timedelta(days=1), fecha_fin=fin,
        cantidad_personas=1, precio_unitario=1, tipo_precio="POR_NOCHE",
        politica_cancelacion="MODERADA", hora_inicio_servicio="15:00", subtotal_modalidad=1,
        total_estimado=1, estado="ACEPTADA")


def test_evaluar_finalizada_queda_pendiente(cliente_viajero, viajero, sitio, hoy):
    r = _finalizada(viajero, sitio, hoy)
    resp = cliente_viajero.post(f"/api/reservas/v1/reservas/{r.id}/evaluacion/",
                                {"calificacion_general": 5, "comentario": "Excelente"})
    assert resp.status_code == 201
    ev = Evaluacion.objects.get(reserva=r)
    assert ev.estado_moderacion == "PENDIENTE"
    # CP-29: pendiente no aparece en la ficha pública
    pub = cliente_viajero.get(f"/api/reservas/v1/emprendimientos/{sitio.emprendimiento_id}/evaluaciones/")
    assert pub.data["count"] == 0


def test_cp27_no_evaluar_dos_veces_ni_vencida_ni_no_finalizada(cliente_viajero, viajero, sitio,
                                                               hoy, solicitud):
    r = _finalizada(viajero, sitio, hoy)
    url = f"/api/reservas/v1/reservas/{r.id}/evaluacion/"
    assert cliente_viajero.post(url, {"calificacion_general": 4}).status_code == 201
    assert cliente_viajero.post(url, {"calificacion_general": 4}).status_code == 409
    vieja = _finalizada(viajero, sitio, hoy, dias_atras=31)
    assert cliente_viajero.post(f"/api/reservas/v1/reservas/{vieja.id}/evaluacion/",
                                {"calificacion_general": 4}).status_code == 409
    rid = cliente_viajero.post("/api/reservas/v1/reservas/", solicitud(), format="json").data["id"]
    assert cliente_viajero.post(f"/api/reservas/v1/reservas/{rid}/evaluacion/",
                                {"calificacion_general": 4}).status_code == 409


def test_cp28_sin_calificacion_general_400(cliente_viajero, viajero, sitio, hoy):
    r = _finalizada(viajero, sitio, hoy)
    resp = cliente_viajero.post(f"/api/reservas/v1/reservas/{r.id}/evaluacion/", {"comentario": "x"})
    assert resp.status_code == 400 and "calificacion_general" in resp.data["detalle"]


def test_mis_reservas_y_cotizar(cliente_viajero, cliente, solicitud, sitio, adicionales):
    cliente_viajero.post("/api/reservas/v1/reservas/", solicitud(), format="json")
    r = cliente_viajero.get("/api/reservas/v1/reservas/mias/")
    assert r.data["count"] == 1 and r.data["results"][0]["estado_texto"] == "Pendiente de respuesta"
    d = solicitud()
    tinaja, desayuno = adicionales
    q = cliente.get("/api/reservas/v1/reservas/cotizar/", {
        "modalidad_id": sitio.id, "fecha_inicio": d["fecha_inicio"], "fecha_fin": d["fecha_fin"],
        "personas": 2, "adicionales": f"{tinaja.id}:1,{desayuno.id}:1"})
    assert q.status_code == 200 and q.data["total_estimado"] == 83000


def test_filtro_aceptadas_excluye_finalizadas(cliente_viajero, viajero, sitio, hoy):
    base = {"viajero": viajero, "modalidad": sitio, "cantidad_personas": 2, "precio_unitario": 1,
            "tipo_precio": "POR_NOCHE", "politica_cancelacion": "MODERADA",
            "hora_inicio_servicio": "15:00", "subtotal_modalidad": 1, "total_estimado": 1,
            "estado": "ACEPTADA"}
    pasada = Reserva.objects.create(fecha_inicio=hoy - timedelta(days=5),
                                    fecha_fin=hoy - timedelta(days=3), **base)
    futura = Reserva.objects.create(fecha_inicio=hoy + timedelta(days=5),
                                    fecha_fin=hoy + timedelta(days=7), **base)
    ids = lambda estado: [r["id"] for r in cliente_viajero.get(  # noqa: E731
        f"/api/reservas/v1/reservas/mias/?estado={estado}").data["results"]]
    assert ids("ACEPTADA") == [futura.id]
    assert ids("FINALIZADA") == [pasada.id]
