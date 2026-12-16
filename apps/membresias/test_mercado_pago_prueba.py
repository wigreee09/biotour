"""Pago del plan con Mercado Pago de prueba (Fase 2). Nunca sale a internet: se simulan las respuestas HTTP."""
import hashlib
import hmac
import json
import uuid
from datetime import timedelta
from unittest import mock

import pytest
import requests
from django.core.exceptions import ValidationError
from django.core.management import call_command
from django.test import Client
from django.urls import reverse
from django.utils import timezone

from apps.afiliacion.models import Plan
from apps.cuentas.models import Usuario
from apps.membresias import mp, ordenes
from apps.membresias.models import OrdenPago, PagoMembresia
from apps.membresias.servicios import iniciar_prueba_gratis, sumar_un_mes

pytestmark = pytest.mark.django_db
CHECKOUT = "https://www.mercadopago.cl/checkout/v1/redirect?order_id=ORDTST123"


@pytest.fixture(autouse=True)
def modo_prueba(settings):
    settings.PASARELA_PAGO = "MERCADO_PAGO_TEST"
    settings.MP_ACCESS_TOKEN, settings.MP_TEST_USER_ID = "token-falso", "123"
    settings.MP_WEBHOOK_SECRET = "secreto-falso"
    settings.SITIO_URL = "http://127.0.0.1:8000"


@pytest.fixture
def suscripcion(camping):
    return iniciar_prueba_gratis(camping, Plan.objects.get(codigo="P1"))


@pytest.fixture
def prestador(emprendedor):
    c = Client()
    c.force_login(emprendedor)
    return c


class Pasarela:
    """Mercado Pago de mentira: recuerda las llamadas y responde con la orden configurada."""

    def __init__(self):
        self.llamadas, self.cambios, self.error = [], {}, None

    def __call__(self, metodo, url, headers=None, json=None, **_):
        self.llamadas.append((metodo, url, headers, json))
        if self.error:
            raise self.error
        if json:
            self.solicitud = json
        datos = {"id": "ORDTST123", "user_id": 123, "currency": "CLP", "status": "created",
                 "checkout_url": CHECKOUT, "total_amount": self.solicitud["total_amount"],
                 "external_reference": self.solicitud["external_reference"], **self.cambios}
        return mock.Mock(status_code=200, json=lambda: datos)

    def acreditar(self, **cambios):
        self.cambios = {"status": "processed", "status_detail": "accredited",
                        "total_paid_amount": self.solicitud["total_amount"], **cambios}


@pytest.fixture
def pasarela(monkeypatch):
    falsa = Pasarela()
    monkeypatch.setattr(mp.requests, "request", falsa)
    return falsa


def iniciar(cliente, suscripcion):
    """Pulsa "Pagar" en Mi membresía y luego "Pagar con Mercado Pago"."""
    r = cliente.post(reverse("membresias:pagar", args=[suscripcion.pk]))
    pago = PagoMembresia.objects.latest("pk")
    assert r.url == reverse("membresias:pago_mp", args=[pago.referencia])
    return pago, cliente.post(reverse("membresias:pago_mp_abrir", args=[pago.referencia]))


def consultar(cliente, pago, datos=None):
    OrdenPago.objects.update(actualizada=timezone.now() - timedelta(seconds=10))
    return cliente.post(reverse("membresias:pago_mp_estado", args=[pago.referencia]), datos or {})


def test_pago_acreditado_activa_la_membresia_en_mi_plan_y_en_el_panel(
        prestador, cliente_emprendedor, suscripcion, pasarela):
    pago, r = iniciar(prestador, suscripcion)
    assert r.url == CHECKOUT
    metodo, url, encabezados, enviado = pasarela.llamadas[0]
    orden = pago.ordenes.get()
    assert (metodo, url) == ("POST", mp.API) and enviado["total_amount"] == "24990"
    assert enviado["external_reference"] == str(pago.referencia)
    assert encabezados["X-Idempotency-Key"] == str(orden.clave) and "token-falso" not in json.dumps(orden.payload)

    assert consultar(prestador, pago).json()["estado"] == "PENDIENTE"  # abrir la ventana no paga nada
    pasarela.acreditar()
    assert consultar(prestador, pago).json()["estado"] == "APROBADO"
    suscripcion.refresh_from_db()
    assert suscripcion.estado == "ACTIVA"
    assert suscripcion.proximo_vencimiento == sumar_un_mes(suscripcion.fecha_fin_prueba)

    # "Mi plan" (React) y el panel de BioTour muestran el mismo pago.
    plan = cliente_emprendedor.get("/api/reservas/v1/emprendedor/suscripcion/").data
    assert plan["pagos"][0]["monto"] == 24990 and plan["pagos"][0]["medio"] == "Mercado Pago Test"
    jefa = Client()
    jefa.force_login(Usuario.objects.create_superuser("jefa@test.cl", "Jefa", "Clave.Segura.2026"))
    assert jefa.get("/membresias/panel/").context["ingresos_mes"] == 24990
    assert "Pago confirmado" in prestador.get(reverse("membresias:pago_mp", args=[pago.referencia])).content.decode()


def test_doble_clic_no_duplica_el_pago_ni_la_orden(prestador, suscripcion, pasarela):
    primero, _ = iniciar(prestador, suscripcion)
    segundo, r = iniciar(prestador, suscripcion)
    assert primero.pk == segundo.pk and PagoMembresia.objects.count() == OrdenPago.objects.count() == 1
    assert r.url == CHECKOUT and [x[0] for x in pasarela.llamadas] == ["POST", "GET"]


def test_consultar_dos_veces_no_regala_un_mes(prestador, suscripcion, pasarela):
    pago, _ = iniciar(prestador, suscripcion)
    pasarela.acreditar()
    consultar(prestador, pago)
    suscripcion.refresh_from_db()
    vence = suscripcion.proximo_vencimiento
    ordenes.conciliar(pago.ordenes.get())
    consultar(prestador, pago)
    suscripcion.refresh_from_db()
    assert suscripcion.proximo_vencimiento == vence


def test_si_falla_la_conexion_se_reintenta_con_la_misma_clave(prestador, suscripcion, pasarela):
    pasarela.error = requests.ConnectionError()
    pago, r = iniciar(prestador, suscripcion)
    assert r.url == reverse("membresias:pago_mp", args=[pago.referencia])
    pasarela.error = None
    _, r = iniciar(prestador, suscripcion)
    assert r.url == CHECKOUT and OrdenPago.objects.count() == 1
    (_, _, antes, cuerpo1), (_, _, despues, cuerpo2) = pasarela.llamadas
    assert antes["X-Idempotency-Key"] == despues["X-Idempotency-Key"] and cuerpo1 == cuerpo2


@pytest.mark.parametrize("cambio", [
    {"total_paid_amount": "1"}, {"total_amount": "119990"}, {"status": "created"}, {"external_reference": "otra"},
    {"status_detail": "partially_refunded"}])
def test_no_acredita_si_algo_no_coincide(prestador, suscripcion, pasarela, cambio):
    pago, _ = iniciar(prestador, suscripcion)
    pasarela.acreditar(**cambio)
    assert consultar(prestador, pago, {"status": "approved"}).json()["estado"] == "PENDIENTE"
    suscripcion.refresh_from_db()
    assert suscripcion.estado == "EN_PRUEBA"


@pytest.mark.parametrize("cambio", [
    {"id": "ORD123"}, {"user_id": 999}, {"currency": "USD"}, {"checkout_url": "https://otro-sitio.example/pagar"}])
def test_rechaza_ordenes_que_no_son_de_la_cuenta_de_prueba(prestador, suscripcion, pasarela, cambio):
    pasarela.cambios = cambio
    pago, r = iniciar(prestador, suscripcion)
    assert r.url == reverse("membresias:pago_mp", args=[pago.referencia])
    assert pago.ordenes.get().mp_id is None


def test_orden_cerrada_permite_otro_intento_con_la_misma_referencia(prestador, suscripcion, pasarela):
    pago, _ = iniciar(prestador, suscripcion)
    pasarela.cambios = {"status": "expired"}
    assert consultar(prestador, pago).json()["cerrada"] is True
    pasarela.cambios = {"id": "ORDTST456"}
    otro, r = iniciar(prestador, suscripcion)
    assert otro.pk == pago.pk and r.url == CHECKOUT
    assert list(pago.ordenes.values_list("mp_id", flat=True)) == ["ORDTST123", "ORDTST456"]


def test_pago_de_un_plan_que_ya_cambio_queda_en_revision(prestador, suscripcion, pasarela):
    pago, _ = iniciar(prestador, suscripcion)
    suscripcion.plan = Plan.objects.get(codigo="P2")
    suscripcion.save()
    pasarela.acreditar()
    assert consultar(prestador, pago).json()["estado"] == "REVISION"
    suscripcion.refresh_from_db()
    assert suscripcion.estado == "EN_PRUEBA"
    with pytest.raises(ValidationError):
        ordenes.preparar_pago(suscripcion)


def test_la_referencia_no_cambia(suscripcion):
    pago = ordenes.preparar_pago(suscripcion)
    pago.referencia = uuid.uuid4()
    with pytest.raises(ValidationError):
        pago.save()


def test_otro_prestador_no_ve_ni_consulta_mi_pago(prestador, suscripcion, pasarela):
    pago, _ = iniciar(prestador, suscripcion)
    intruso = Client()
    intruso.force_login(Usuario.objects.create_user("otro@test.cl", "Otro", "Clave.Segura.2026", rol="EMPRENDEDOR"))
    assert intruso.get(reverse("membresias:pago_mp", args=[pago.referencia])).status_code == 404
    assert consultar(intruso, pago).status_code == 404
    assert prestador.get(reverse("membresias:pago_mp_estado", args=[pago.referencia])).status_code == 405


def test_en_modo_mercado_pago_no_se_puede_aprobar_un_pago_simulado(prestador, suscripcion):
    pago = PagoMembresia.objects.create(suscripcion=suscripcion, plan=suscripcion.plan, tipo="NUEVA", monto=24990,
                                        periodo=timezone.localdate(), pasarela="SIMULADA")
    url = reverse("membresias:pago_simulado", args=[pago.pk])
    assert prestador.post(url, {"resultado": "aprobar"}).status_code == 404


def test_aviso_de_mercado_pago_exige_firma(prestador, suscripcion, pasarela):
    pago, _ = iniciar(prestador, suscripcion)
    pasarela.acreditar()
    url = reverse("membresias:webhook_ordenes") + "?data.id=ORDTST123"
    cuerpo = {"type": "order", "data": {"id": "ORDTST123"}}

    def avisar(secreto):
        firma = hmac.new(secreto, b"id:ordtst123;request-id:abc;ts:1;", hashlib.sha256).hexdigest()
        return Client().post(url, cuerpo, content_type="application/json",
                             headers={"x-signature": f"ts=1,v1={firma}", "x-request-id": "abc"}).status_code

    assert avisar(b"otro") == 401
    pago.refresh_from_db()
    assert pago.estado == "PENDIENTE"
    assert avisar(b"secreto-falso") == 200
    pago.refresh_from_db()
    assert pago.estado == "APROBADO"


def test_conciliar_pagos_acredita_lo_pendiente(prestador, suscripcion, pasarela, capsys):
    pago, _ = iniciar(prestador, suscripcion)
    pasarela.acreditar()
    call_command("conciliar_pagos")
    pago.refresh_from_db()
    assert pago.estado == "APROBADO" and "Aprobado" in capsys.readouterr().out
