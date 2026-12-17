"""Correos que no llegan: un envío fallido no rompe nada, se puede pedir otra vez y se puede cambiar la contraseña."""
import re
from smtplib import SMTPException
from unittest import mock

from django.core import mail
from django.core.cache import cache
from django.test import TestCase, override_settings
from django.urls import reverse

from apps.comun.correo import CONSOLA

from .models import Rol, Usuario

CLAVE = 'Laja.Antuco26'
NUEVA = 'Quilleco.Rio27'
DATOS = {'nombre': 'Ana Rojas', 'email': 'ana@correo.cl', 'password1': CLAVE, 'password2': CLAVE,
         'idioma_preferido': 'es', 'acepta_terminos': 'on'}
SIN_CORREO = mock.patch('apps.comun.correo.send_mail', side_effect=SMTPException('servidor caído'))


def enlace(patron):
    return re.search(patron, mail.outbox[-1].body).group(0)


class Base(TestCase):
    def setUp(self):
        cache.clear()
        self.addCleanup(cache.clear)

    def ingresar(self, clave=CLAVE, correo='ana@correo.cl'):
        return self.client.post(reverse('cuentas:login'), {'username': correo, 'password': clave})

    def pedir(self, ruta, correo='ana@correo.cl', **extra):
        return self.client.post(reverse(f'cuentas:{ruta}'), {'email': correo, **extra})


class RegistroSinCorreoTests(Base):
    def test_si_el_correo_falla_la_cuenta_queda_y_se_puede_reenviar(self):
        with SIN_CORREO, self.assertLogs('biotour.correo', 'ERROR'):
            respuesta = self.client.post(reverse('cuentas:registro'), DATOS)
        self.assertContains(respuesta, 'Tu cuenta quedó creada')
        self.assertContains(respuesta, 'No pudimos enviar el correo')
        self.assertContains(respuesta, reverse('cuentas:reenviar_correo'))
        self.pedir('reenviar_correo')
        self.client.get(enlace(r'/cuenta/verificar/\S+/'))
        self.assertEqual(self.ingresar().status_code, 302)

    def test_correo_repetido_ofrece_ayuda(self):
        self.client.post(reverse('cuentas:registro'), DATOS)
        respuesta = self.client.post(reverse('cuentas:registro'), DATOS)
        self.assertContains(respuesta, 'Ya existe una cuenta')
        self.assertContains(respuesta, reverse('cuentas:olvide_clave'))


class ReenvioTests(Base):
    def setUp(self):
        super().setUp()
        self.ana = Usuario.objects.create_user('ana@correo.cl', 'Ana', CLAVE)

    def test_ingreso_sin_confirmar_ofrece_el_reenvio(self):
        respuesta = self.ingresar()
        self.assertContains(respuesta, 'Enviar de nuevo el correo de confirmación')
        self.assertContains(respuesta, 'name="email" value="ana@correo.cl"')

    def test_con_clave_incorrecta_no_ofrece_el_reenvio(self):
        self.assertNotContains(self.ingresar('otra'), 'Enviar de nuevo el correo de confirmación')

    def test_reenvia_y_recuerda_la_ficha(self):
        self.pedir('reenviar_correo', ' ANA@correo.cl ', next='/app/emprendimientos/3')
        self.assertEqual(mail.outbox[0].to, ['ana@correo.cl'])
        self.assertIn('next=%2Fapp%2Femprendimientos%2F3', mail.outbox[0].body)

    def test_no_revela_si_el_correo_existe(self):
        self.ana.correo_verificado = True
        self.ana.save()
        for correo in ('ana@correo.cl', 'nadie@correo.cl'):
            with self.subTest(correo):
                self.assertContains(self.pedir('reenviar_correo', correo), 'Si ese correo tiene algo pendiente')
        self.assertEqual(mail.outbox, [])

    def test_no_se_puede_pedir_dos_veces_seguidas(self):
        self.pedir('reenviar_correo')
        self.assertContains(self.pedir('reenviar_correo'), 'Ya lo pediste hace poco')
        self.assertEqual(len(mail.outbox), 1)

    def test_maximo_por_hora(self):
        with mock.patch('apps.cuentas.reenvio.ESPERA_SEGUNDOS', 0):
            for _ in range(8):
                self.pedir('reenviar_correo')
        self.assertEqual(len(mail.outbox), 5)

    def test_cuenta_bloqueada_no_recibe_nada(self):
        Usuario.objects.update(bloqueado=True)
        self.pedir('reenviar_correo')
        self.pedir('olvide_clave')
        self.assertEqual(mail.outbox, [])

    def test_avisa_si_el_reenvio_falla(self):
        with SIN_CORREO, self.assertLogs('biotour.correo', 'ERROR'):
            self.assertContains(self.pedir('reenviar_correo'), 'No pudimos enviar el correo')

    def test_emprendedor_sin_clave_recibe_el_enlace_para_crearla(self):
        Usuario.objects.create_user('luis@correo.cl', 'Luis', None, rol=Rol.EMPRENDEDOR)
        self.pedir('reenviar_correo', 'luis@correo.cl')
        pagina = self.client.get(enlace(r'/cuenta/crear-clave/\S+/'), follow=True)
        self.assertContains(pagina, 'Crea tu contraseña')


class ModoPruebaTests(Base):
    """Sin correo configurado y en desarrollo, el viajero puede confirmar su cuenta desde la pantalla."""

    @override_settings(DEBUG=True, EMAIL_BACKEND=CONSOLA, SITIO_URL='')
    def test_muestra_el_enlace_de_confirmacion(self):
        respuesta = self.client.post(reverse('cuentas:registro'), DATOS)
        self.assertContains(respuesta, 'Modo de prueba')
        self.client.get(re.search(r'/cuenta/verificar/[^"]+', respuesta.content.decode()).group(0))
        self.assertTrue(Usuario.objects.get().correo_verificado)

    @override_settings(DEBUG=True, EMAIL_BACKEND=CONSOLA)
    def test_nunca_muestra_el_enlace_de_una_clave(self):
        Usuario.objects.create_superuser('admin@correo.cl', 'Admin', CLAVE)
        Usuario.objects.create_user('luis@correo.cl', 'Luis', None, rol=Rol.EMPRENDEDOR)
        for ruta, correo in (('olvide_clave', 'admin@correo.cl'), ('reenviar_correo', 'luis@correo.cl')):
            with self.subTest(ruta):
                respuesta = self.pedir(ruta, correo)
                self.assertContains(respuesta, 'Modo de prueba')
                self.assertNotContains(respuesta, 'crear-clave')

    @override_settings(EMAIL_BACKEND=CONSOLA)
    def test_en_produccion_no_muestra_enlaces(self):
        respuesta = self.client.post(reverse('cuentas:registro'), DATOS)
        self.assertNotContains(respuesta, '/cuenta/verificar/')


class OlvideClaveTests(Base):
    def setUp(self):
        super().setUp()
        self.ana = Usuario.objects.create_user('ana@correo.cl', 'Ana', CLAVE)

    def cambiar(self, url):
        formulario = self.client.get(url, follow=True)
        self.assertContains(formulario, 'Elige una contraseña nueva')
        return self.client.post(formulario.request['PATH_INFO'],
                                {'new_password1': NUEVA, 'new_password2': NUEVA}, follow=True)

    def test_cambia_la_clave_y_confirma_el_correo(self):
        self.pedir('olvide_clave')
        url = enlace(r'/cuenta/crear-clave/\S+/')
        self.assertContains(self.cambiar(url), 'Contraseña guardada')
        self.assertContains(self.ingresar(CLAVE), 'mensaje error')
        self.assertEqual(self.ingresar(NUEVA).status_code, 302)
        self.client.logout()
        self.assertContains(self.client.get(url, follow=True), 'Enlace no válido')  # sirve una sola vez

    def test_no_revela_si_el_correo_existe(self):
        for correo in ('ana@correo.cl', 'nadie@correo.cl'):
            with self.subTest(correo):
                self.assertContains(self.pedir('olvide_clave', correo), 'Si ese correo tiene una cuenta')
        self.assertEqual(len(mail.outbox), 1)

    def test_pantallas_en_ingles_y_portugues(self):
        for idioma, texto in (('en', 'I forgot my password'), ('pt', 'Esqueci minha senha')):
            with self.subTest(idioma):
                self.client.post(reverse('set_language'), {'language': idioma, 'next': '/'})
                self.assertContains(self.client.get(reverse('cuentas:login')), texto)
                self.assertContains(self.client.get(reverse('cuentas:olvide_clave')), texto)
