"""Respuesta de BioTour al emprendedor: si el correo no sale, la decisión queda guardada y se puede reenviar."""
import re
from smtplib import SMTPException
from unittest import mock

from django.core import mail
from django.core.cache import cache
from django.test import TransactionTestCase, override_settings
from django.urls import reverse

from apps.afiliacion.models import EstadoSolicitud, Plan, SolicitudAfiliacion
from apps.catalogos.models import Categoria, Comuna
from apps.comun.correo import CONSOLA
from apps.cuentas.models import Usuario

CLAVE = 'Antuco.2026x'


class CorreoResolucionTests(TransactionTestCase):
    """TransactionTestCase: los correos salen de verdad al guardar la decisión, como en el sitio."""
    serialized_rollback = True  # planes, comunas y categorías los crean las migraciones

    def setUp(self):
        cache.clear()
        self.admin = Usuario.objects.create_superuser('admin@biotour.cl', 'Admin', CLAVE)
        self.client.force_login(self.admin)
        self.solicitud = SolicitudAfiliacion.objects.create(
            comuna=Comuna.objects.first(), categoria=Categoria.objects.first(), plan=Plan.objects.first(),
            situacion_tributaria='SIN_INICIO', tipo_persona='NATURAL', rut_solicitante='12.345.678-5',
            nombre_responsable='Luis Soto', nombre_emprendimiento='Ruca Antuco',
            telefono_privado='+56 9 1111 1111', email_contacto='luis@correo.cl', direccion_exacta='Camino 1',
            acepta_terminos=True, acepta_compromiso_calidad=True)
        self.detalle = reverse('panel:solicitud', args=[self.solicitud.pk])

    def resolver(self, accion, **extra):
        return self.client.post(reverse('panel:solicitud_resolver', args=[self.solicitud.pk]),
                                {'accion': accion, **extra}, follow=True)

    def reenviar(self):
        return self.client.post(reverse('panel:solicitud_reenviar', args=[self.solicitud.pk]), follow=True)

    def estado(self):
        return SolicitudAfiliacion.objects.get(pk=self.solicitud.pk).estado

    def test_aprobar_sin_correo_avisa_y_el_reenvio_permite_crear_la_clave(self):
        with mock.patch('apps.comun.correo.send_mail', side_effect=SMTPException('caído')), \
                self.assertLogs('biotour.correo', 'ERROR'):
            respuesta = self.resolver('aprobar_informal')
        self.assertContains(respuesta, 'el correo al emprendedor no salió')
        self.assertContains(respuesta, 'Enviar de nuevo el correo')
        self.assertEqual(self.estado(), EstadoSolicitud.APROBADA)

        self.assertContains(self.reenviar(), 'Se envió de nuevo el correo')
        self.client.logout()
        url = re.search(r'/cuenta/crear-clave/\S+/', mail.outbox[-1].body).group(0)
        formulario = self.client.get(url, follow=True)
        self.client.post(formulario.request['PATH_INFO'], {'new_password1': CLAVE, 'new_password2': CLAVE})
        self.assertTrue(self.client.login(username='luis@correo.cl', password=CLAVE))

    def test_observada_reenvia_el_mismo_enlace_vigente(self):
        self.resolver('observar', campos=['direccion_exacta'], motivo='Falta el número de la casa')
        self.reenviar()
        self.client.logout()
        self.client.post(reverse('cuentas:reenviar_correo'), {'email': 'luis@correo.cl'})
        enlaces = {re.search(r'/afiliate/corregir/\S+/', m.body).group(0) for m in mail.outbox}
        self.assertEqual((len(mail.outbox), len(enlaces)), (3, 1))
        self.assertContains(self.client.get(enlaces.pop()), 'Corrige tu solicitud')

    def test_rechazada_se_puede_reenviar_y_pendiente_no(self):
        self.assertNotContains(self.client.get(self.detalle), 'Enviar de nuevo el correo')
        self.assertContains(self.reenviar(), 'no tiene un correo para enviar')
        self.assertEqual(mail.outbox, [])
        self.resolver('rechazar', motivo='Fuera de la región del Biobío')
        self.assertContains(self.reenviar(), 'Se envió de nuevo el correo')

    def test_solo_un_administrador_puede_reenviar(self):
        self.resolver('rechazar', motivo='Fuera de la región del Biobío')
        self.client.force_login(Usuario.objects.create_user('v@correo.cl', 'V', CLAVE))
        url = reverse('panel:solicitud_reenviar', args=[self.solicitud.pk])
        self.assertEqual(self.client.post(url).status_code, 403)

    def test_enlace_en_pantalla_solo_en_modo_de_prueba(self):
        self.resolver('aprobar_informal')
        self.assertNotContains(self.client.get(self.detalle), 'crear-clave')
        with override_settings(DEBUG=True, EMAIL_BACKEND=CONSOLA):
            self.assertContains(self.client.get(self.detalle), 'crear-clave')
