"""
Pruebas del registro del viajero y la verificación de su correo (HU-07).

Se ejecutan con:  python manage.py test apps.cuentas
"""
import re

from django.core import mail
from django.test import TestCase
from django.urls import reverse

from .models import Usuario

DATOS = {'nombre': 'Ana Rojas', 'email': 'Ana@Correo.cl', 'password1': 'Laja.Antuco26',
         'password2': 'Laja.Antuco26', 'idioma_preferido': 'es', 'acepta_terminos': 'on'}


class RegistroViajeroTests(TestCase):

    def registrar(self, **cambios):
        return self.client.post(reverse('cuentas:registro'), {**DATOS, **cambios})

    def enlace_del_correo(self):
        """Devuelve la ruta /cuenta/verificar/... que llegó en el último correo."""
        return re.search(r'/cuenta/verificar/\S+/', mail.outbox[-1].body).group(0)

    def test_registro_crea_viajero_sin_verificar_y_envia_correo(self):
        respuesta = self.registrar()
        self.assertContains(respuesta, 'Revisa tu correo')
        usuario = Usuario.objects.get(email='ana@correo.cl')
        self.assertEqual(usuario.rol, 'VIAJERO')
        self.assertFalse(usuario.correo_verificado)
        self.assertTrue(usuario.acepta_terminos)
        self.assertTrue(usuario.password.startswith('argon2'))
        self.assertEqual(len(mail.outbox), 1)
        self.assertIn('/cuenta/verificar/', mail.outbox[0].body)

    def test_correo_repetido_no_se_acepta(self):
        Usuario.objects.create_user('ana@correo.cl', 'Ana', 'Laja.Antuco26')
        self.registrar()
        self.assertEqual(Usuario.objects.filter(email='ana@correo.cl').count(), 1)

    def test_contrasenas_distintas(self):
        respuesta = self.registrar(password2='OtraClave.99')
        self.assertContains(respuesta, 'no coinciden')
        self.assertFalse(Usuario.objects.exists())

    def test_contrasena_debil_no_se_acepta(self):
        self.registrar(password1='12345678', password2='12345678')
        self.assertFalse(Usuario.objects.exists())

    def test_debe_aceptar_terminos(self):
        datos = dict(DATOS)
        datos.pop('acepta_terminos')
        self.client.post(reverse('cuentas:registro'), datos)
        self.assertFalse(Usuario.objects.exists())

    def test_no_puede_ingresar_sin_verificar(self):
        self.registrar()
        respuesta = self.client.post(reverse('cuentas:login'),
                                     {'username': 'ana@correo.cl', 'password': 'Laja.Antuco26'})
        self.assertContains(respuesta, 'Debes confirmar tu correo')
        self.assertNotIn('_auth_user_id', self.client.session)

    def test_enlace_verifica_y_luego_puede_ingresar(self):
        self.registrar()
        respuesta = self.client.get(self.enlace_del_correo())
        self.assertContains(respuesta, 'Correo confirmado')
        self.assertTrue(Usuario.objects.get(email='ana@correo.cl').correo_verificado)
        respuesta = self.client.post(reverse('cuentas:login'),
                                     {'username': 'ana@correo.cl', 'password': 'Laja.Antuco26'})
        self.assertEqual(respuesta.status_code, 302)
        self.assertIn('_auth_user_id', self.client.session)

    def test_enlace_sirve_una_sola_vez(self):
        self.registrar()
        enlace = self.enlace_del_correo()
        self.client.get(enlace)
        self.assertEqual(self.client.get(enlace).status_code, 410)

    def test_enlace_alterado_no_sirve(self):
        self.registrar()
        alterado = self.enlace_del_correo()[:-3] + 'xx/'
        self.assertEqual(self.client.get(alterado).status_code, 410)
        self.assertFalse(Usuario.objects.get(email='ana@correo.cl').correo_verificado)

    def test_administrador_ingresa_sin_verificacion_adicional(self):
        Usuario.objects.create_superuser('admin@biotour.cl', 'Admin', 'Antuco2026')
        respuesta = self.client.post(reverse('cuentas:login'),
                                     {'username': 'admin@biotour.cl', 'password': 'Antuco2026'})
        self.assertEqual(respuesta.status_code, 302)
