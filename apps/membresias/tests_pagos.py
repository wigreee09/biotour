"""
Pruebas de membresías: pago con pasarela intercambiable, vencimientos y panel de ingresos (CC-08).

Se ejecutan con:  python manage.py test apps.membresias
"""
from datetime import date, timedelta
from unittest import mock

from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils import timezone

from apps.cuentas.models import Usuario
from apps.panel.servicios import aprobar_solicitud
from apps.panel.tests import crear_solicitud

from . import servicios
from .models import PagoMembresia
from .pasarela import PasarelaMercadoPago, PasarelaSimulada, obtener_pasarela


@override_settings(PASARELA_PAGO='SIMULADA')
class MembresiasTests(TestCase):

    def setUp(self):
        self.admin = Usuario.objects.create_superuser('admin@biotour.cl', 'Admin', 'Antuco2026')
        self.e = aprobar_solicitud(crear_solicitud(), self.admin, 'INFORMAL')
        self.s = self.e.suscripcion
        self.emprendedor = self.e.emprendedor
        self.emprendedor.set_password('Laja.Antuco26')
        self.emprendedor.save()
        self.client.force_login(self.emprendedor)

    def pagar_y_responder(self, resultado='aprobar'):
        respuesta = self.client.post(reverse('membresias:pagar', args=[self.s.pk]))
        pago = PagoMembresia.objects.latest('id_pago')
        self.assertRedirects(respuesta, reverse('membresias:pago_simulado', args=[pago.pk]),
                             fetch_redirect_response=False)
        self.client.post(reverse('membresias:pago_simulado', args=[pago.pk]), {'resultado': resultado})
        pago.refresh_from_db()
        self.s.refresh_from_db()
        return pago

    def test_por_defecto_se_usa_la_pasarela_simulada(self):
        self.assertIsInstance(obtener_pasarela(), PasarelaSimulada)

    def test_mi_membresia_muestra_plan_y_prueba_gratis(self):
        respuesta = self.client.get(reverse('membresias:mi_membresia'))
        self.assertContains(respuesta, 'Presencia Digital')
        self.assertContains(respuesta, 'En prueba gratis')
        self.assertContains(respuesta, '$24.990')

    def test_pago_aprobado_activa_la_membresia_sin_perder_la_prueba(self):
        pago = self.pagar_y_responder('aprobar')
        self.assertEqual(pago.estado, 'APROBADO')
        self.assertEqual(pago.monto, 24990)
        self.assertEqual(self.s.estado, 'ACTIVA')
        self.assertEqual(self.s.proximo_vencimiento, servicios.sumar_un_mes(self.s.fecha_fin_prueba))

    def test_pago_rechazado_no_cambia_la_membresia(self):
        pago = self.pagar_y_responder('rechazar')
        self.assertEqual(pago.estado, 'RECHAZADO')
        self.assertEqual(self.s.estado, 'EN_PRUEBA')

    def test_un_pago_no_se_procesa_dos_veces(self):
        pago = self.pagar_y_responder('aprobar')
        vencimiento = self.s.proximo_vencimiento
        servicios.confirmar_pago(pago, aprobado=True)
        self.s.refresh_from_db()
        self.assertEqual(self.s.proximo_vencimiento, vencimiento)

    def test_prueba_terminada_queda_vencida(self):
        self.s.fecha_inicio_prueba = timezone.localdate() - timedelta(days=20)
        self.s.fecha_fin_prueba = timezone.localdate() - timedelta(days=5)
        self.s.save()
        self.assertEqual(servicios.actualizar_vencimientos(), 1)
        self.s.refresh_from_db()
        self.assertEqual(self.s.estado, 'VENCIDA')

    def test_vencida_puede_pagar_y_reactivarse(self):
        self.s.fecha_inicio_prueba = timezone.localdate() - timedelta(days=20)
        self.s.fecha_fin_prueba = timezone.localdate() - timedelta(days=5)
        self.s.estado = 'VENCIDA'
        self.s.save()
        self.pagar_y_responder('aprobar')
        self.assertEqual(self.s.estado, 'ACTIVA')
        self.assertEqual(self.s.proximo_vencimiento, servicios.sumar_un_mes(timezone.localdate()))

    def test_plan_a_convenir_sin_precio_no_se_puede_pagar(self):
        from apps.afiliacion.models import Plan
        self.s.plan = Plan.objects.get(codigo='P3')
        self.s.save()
        self.client.post(reverse('membresias:pagar', args=[self.s.pk]))
        self.assertFalse(PagoMembresia.objects.exists())

    def test_sumar_un_mes_respeta_fin_de_mes(self):
        self.assertEqual(servicios.sumar_un_mes(date(2027, 1, 31)), date(2027, 2, 28))
        self.assertEqual(servicios.sumar_un_mes(date(2026, 12, 15)), date(2027, 1, 15))

    def test_otro_emprendedor_no_puede_pagar_mi_membresia(self):
        otro = Usuario.objects.create_user('otro@correo.cl', 'Otro', 'Laja.Antuco26', rol='EMPRENDEDOR')
        self.client.force_login(otro)
        self.assertEqual(self.client.post(reverse('membresias:pagar', args=[self.s.pk])).status_code, 404)

    def test_viajero_no_entra_a_mi_membresia(self):
        viajero = Usuario.objects.create_user('v@correo.cl', 'Viajero', 'Laja.Antuco26')
        self.client.force_login(viajero)
        self.assertEqual(self.client.get(reverse('membresias:mi_membresia')).status_code, 403)

    def test_panel_muestra_solo_ingresos_por_membresias(self):
        self.pagar_y_responder('aprobar')
        self.client.force_login(self.admin)
        respuesta = self.client.get(reverse('membresias:panel'))
        self.assertContains(respuesta, 'Membresías e ingresos')
        self.assertContains(respuesta, '$24.990')
        self.assertContains(respuesta, 'no se muestran aquí')

    def test_panel_suma_el_pago_en_los_ingresos_de_este_mes(self):
        self.pagar_y_responder('aprobar')
        self.client.force_login(self.admin)
        respuesta = self.client.get(reverse('membresias:panel'))
        self.assertEqual(respuesta.context['ingresos_mes'], 24990)
        self.assertEqual(respuesta.context['ingresos_total'], 24990)

    def test_emprendedor_no_entra_al_panel_de_ingresos(self):
        self.assertEqual(self.client.get(reverse('membresias:panel')).status_code, 403)


@override_settings(PASARELA_PAGO='MERCADO_PAGO', MERCADOPAGO_ACCESS_TOKEN='TEST-token')
class MercadoPagoTests(TestCase):
    """Se simula la respuesta del SDK de Mercado Pago: las pruebas no salen a internet."""

    def setUp(self):
        admin = Usuario.objects.create_superuser('admin@biotour.cl', 'Admin', 'Antuco2026')
        self.e = aprobar_solicitud(crear_solicitud(), admin, 'INFORMAL')

    @mock.patch('mercadopago.SDK')
    def test_crea_el_cobro_en_mercado_pago(self, sdk):
        sdk.return_value.preference.return_value.create.return_value = {
            'response': {'id': 'PREF-1', 'init_point': 'https://www.mercadopago.cl/checkout/PREF-1'}}
        pago, url = servicios.iniciar_pago(self.e.suscripcion)
        self.assertEqual(url, 'https://www.mercadopago.cl/checkout/PREF-1')
        self.assertEqual(pago.pasarela, 'MERCADO_PAGO')
        enviado = sdk.return_value.preference.return_value.create.call_args[0][0]
        self.assertEqual(enviado['items'][0]['unit_price'], 24990)
        self.assertEqual(enviado['external_reference'], str(pago.pk))

    @mock.patch('mercadopago.SDK')
    def test_webhook_consulta_el_estado_real_y_activa(self, sdk):
        sdk.return_value.preference.return_value.create.return_value = {
            'response': {'id': 'PREF-1', 'init_point': 'https://www.mercadopago.cl/checkout/PREF-1'}}
        pago, _ = servicios.iniciar_pago(self.e.suscripcion)
        sdk.return_value.payment.return_value.get.return_value = {
            'response': {'status': 'approved', 'external_reference': str(pago.pk)}}
        self.client.post(reverse('membresias:webhook_mercadopago') + '?data.id=999')
        pago.refresh_from_db()
        self.assertEqual(pago.estado, 'APROBADO')
        self.assertIsInstance(obtener_pasarela(), PasarelaMercadoPago)
