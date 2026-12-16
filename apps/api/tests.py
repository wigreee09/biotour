"""
Pruebas de integración de la API para el módulo de Reservas (CC-06).

Se ejecutan con:  python manage.py test apps.api
"""
from django.core.cache import cache
from django.test import TestCase, override_settings
from django.urls import reverse

from apps.catalogos.models import PoliticaCancelacion
from apps.cuentas.models import Usuario
from apps.membresias import gestion
from apps.panel.servicios import aprobar_solicitud
from apps.panel.tests import crear_solicitud

TOKEN = 'token-de-prueba-reservas'


@override_settings(RESERVAS_API_TOKEN=TOKEN)
class ApiReservasTests(TestCase):

    def setUp(self):
        cache.clear()
        self.admin = Usuario.objects.create_superuser('admin@biotour.cl', 'Admin', 'Antuco2026')
        self.informal = aprobar_solicitud(crear_solicitud(), self.admin, 'INFORMAL')
        self.formal = aprobar_solicitud(
            crear_solicitud(nombre_emprendimiento='Refugio Volcán Antuco', email_contacto='r@correo.cl',
                            situacion_tributaria='CON_INICIO', rut_solicitante='12.345.678-5'),
            self.admin, 'FORMAL', inicio_verificado=True)
        self.formal.formal.politica = PoliticaCancelacion.objects.get(nombre='Moderada')
        self.formal.formal.save()

    def get(self, url, token=TOKEN):
        cabeceras = {'HTTP_AUTHORIZATION': f'Bearer {token}'} if token else {}
        return self.client.get(url, **cabeceras)

    def test_estado_es_publico(self):
        respuesta = self.client.get(reverse('api:estado'))
        self.assertEqual(respuesta.json()['estado'], 'ok')

    def test_sin_token_responde_403(self):
        self.assertEqual(self.get(reverse('api:emprendimientos'), token=None).status_code, 403)

    def test_token_incorrecto_responde_403(self):
        self.assertEqual(self.get(reverse('api:emprendimientos'), token='otro').status_code, 403)

    @override_settings(RESERVAS_API_TOKEN='')
    def test_sin_token_configurado_rechaza_todo(self):
        self.assertEqual(self.get(reverse('api:emprendimientos'), token='').status_code, 403)

    def test_lista_solo_formales_vigentes(self):
        datos = self.get(reverse('api:emprendimientos')).json()
        self.assertEqual([d['nombre'] for d in datos], ['Refugio Volcán Antuco'])
        self.assertTrue(datos[0]['acepta_reservas'])
        self.assertEqual(datos[0]['comuna'], 'Antuco')

    def test_detalle_incluye_politica_de_cancelacion(self):
        datos = self.get(reverse('api:emprendimiento', args=[self.formal.pk])).json()
        self.assertEqual(datos['politica_cancelacion']['nombre'], 'Moderada')
        self.assertIn({'horas_antes': 24, 'porcentaje_reembolso': 50}, datos['politica_cancelacion']['tramos'])

    def test_informal_no_se_entrega_a_reservas(self):
        self.assertEqual(self.get(reverse('api:emprendimiento', args=[self.informal.pk])).status_code, 404)

    def test_emprendimiento_oculto_no_acepta_reservas(self):
        gestion.ocultar(self.formal, self.admin, 'Pago pendiente')
        self.assertEqual(self.get(reverse('api:emprendimientos')).json(), [])
        datos = self.get(reverse('api:emprendimiento', args=[self.formal.pk])).json()
        self.assertFalse(datos['acepta_reservas'])

    def test_no_expone_datos_privados(self):
        datos = self.get(reverse('api:emprendimiento', args=[self.formal.pk])).json()
        for privado in ('rut', 'telefono_privado', 'direccion_exacta', 'email'):
            self.assertNotIn(privado, datos)
