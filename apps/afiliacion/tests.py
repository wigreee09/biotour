"""
Pruebas de la corrección de solicitudes con enlace de un solo uso.

Se ejecutan con:  python manage.py test apps.afiliacion
"""
import uuid

from django.core import mail
from django.test import TestCase
from django.urls import reverse

from apps.cuentas.models import Usuario
from apps.panel.servicios import observar_solicitud
from apps.panel.tests import crear_solicitud


class CorreccionSolicitudTests(TestCase):

    def setUp(self):
        self.admin = Usuario.objects.create_superuser('admin@biotour.cl', 'Admin', 'Antuco2026')
        self.solicitud = crear_solicitud()
        self.enlace = observar_solicitud(self.solicitud, self.admin, ['rut_solicitante', 'whatsapp'],
                                         'El RUT no coincide con el documento enviado.')
        self.url = reverse('afiliacion:corregir', args=[self.enlace.token])

    def test_formulario_muestra_solo_campos_observados(self):
        respuesta = self.client.get(self.url)
        self.assertEqual(respuesta.status_code, 200)
        self.assertEqual(list(respuesta.context['form'].fields), ['rut_solicitante', 'whatsapp'])
        self.assertNotContains(respuesta, 'name="email_contacto"')

    def test_corregir_reenvia_la_solicitud_y_usa_el_enlace(self):
        self.client.post(self.url, {'rut_solicitante': '12.345.678-5', 'whatsapp': '+56 9 3333 3333'})
        self.solicitud.refresh_from_db()
        self.enlace.refresh_from_db()
        self.assertEqual(self.solicitud.estado, 'REENVIADA')
        self.assertEqual(self.solicitud.rut_solicitante, '12.345.678-5')
        self.assertEqual(self.solicitud.campos_observados, [])
        self.assertTrue(self.enlace.usado)
        self.assertIsNotNone(self.enlace.fecha_uso)

    def test_no_cambia_campos_que_no_fueron_observados(self):
        self.client.post(self.url, {'rut_solicitante': '12.345.678-5', 'whatsapp': '+56 9 3333 3333',
                                    'email_contacto': 'otro@correo.cl'})
        self.solicitud.refresh_from_db()
        self.assertEqual(self.solicitud.email_contacto, 'ana@correo.cl')

    def test_rut_invalido_no_se_acepta(self):
        respuesta = self.client.post(self.url, {'rut_solicitante': '12.345.678-9', 'whatsapp': ''})
        self.assertEqual(respuesta.status_code, 200)
        self.solicitud.refresh_from_db()
        self.assertEqual(self.solicitud.estado, 'OBSERVADA')

    def test_enlace_no_se_puede_usar_dos_veces(self):
        self.client.post(self.url, {'rut_solicitante': '12.345.678-5', 'whatsapp': ''})
        segunda = self.client.get(self.url)
        self.assertEqual(segunda.status_code, 410)

    def test_enlace_desactivado_por_biotour_no_sirve(self):
        self.enlace.desactivado = True
        self.enlace.save()
        self.assertEqual(self.client.get(self.url).status_code, 410)

    def test_token_inexistente(self):
        respuesta = self.client.get(reverse('afiliacion:corregir', args=[uuid.uuid4()]))
        self.assertEqual(respuesta.status_code, 410)

    def test_envia_correo_al_emprendedor_y_a_biotour(self):
        mail.outbox.clear()
        with self.captureOnCommitCallbacks(execute=True):
            self.client.post(self.url, {'rut_solicitante': '12.345.678-5', 'whatsapp': ''})
        destinatarios = [m.to[0] for m in mail.outbox]
        self.assertIn('ana@correo.cl', destinatarios)
        self.assertIn('admin@biotour.cl', destinatarios)

    def test_solicitud_reenviada_vuelve_a_la_lista_del_panel(self):
        self.client.post(self.url, {'rut_solicitante': '12.345.678-5', 'whatsapp': ''})
        self.client.force_login(self.admin)
        respuesta = self.client.get(reverse('panel:solicitudes'))
        self.assertContains(respuesta, 'Cabañas del Laja')
