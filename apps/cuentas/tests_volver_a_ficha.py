"""Viajero sin cuenta que quiere reservar: crea su cuenta, confirma el correo, inicia sesión y vuelve a la ficha."""
import re

from django.core import mail
from django.test import TestCase, override_settings

from apps.cuentas.models import Usuario
from apps.usuarios.serializers import datos_sesion

DESTINO = '/app/emprendimientos/3'
DATOS = {'nombre': 'Paula Viajera', 'email': 'paula@correo.cl', 'password1': 'Clave.Segura.2026',
         'password2': 'Clave.Segura.2026', 'idioma_preferido': 'es', 'acepta_terminos': 'on'}


@override_settings(SITIO_URL='http://testserver')
class VolverALaFichaTests(TestCase):

    def test_flujo_completo_vuelve_a_la_ficha(self):
        self.assertContains(self.client.get(f'/cuenta/ingresar/?next={DESTINO}'), f'/cuenta/registro/?next={DESTINO}')
        r = self.client.get(f'/cuenta/registro/?next={DESTINO}')
        self.assertContains(r, 'volverás a la ficha')
        self.assertContains(r, f'name="next" value="{DESTINO}"')
        self.client.post('/cuenta/registro/', {**DATOS, 'next': DESTINO})
        enlace = re.search(r'http://testserver(\S+)', mail.outbox[0].body).group(1)
        self.assertIn('next=%2Fapp%2Femprendimientos%2F3', enlace)
        self.assertContains(self.client.get(enlace), f'/cuenta/ingresar/?next={DESTINO}')
        r = self.client.post('/cuenta/ingresar/', {'username': 'paula@correo.cl', 'password': 'Clave.Segura.2026',
                                                   'next': DESTINO})
        self.assertRedirects(r, DESTINO, fetch_redirect_response=False)

    def test_los_terminos_no_se_piden_otra_vez_al_reservar(self):
        self.client.post('/cuenta/registro/', DATOS)
        viajera = Usuario.objects.get(email='paula@correo.cl')
        self.assertTrue(viajera.declara_mayor_edad)
        self.assertFalse(datos_sesion(viajera)['requiere_aceptar_terminos'])

    def test_un_destino_externo_se_ignora(self):
        for malo in ('https://sitio-malo.com/', '//sitio-malo.com/', '/\\sitio-malo.com', 'javascript:alert(1)'):
            with self.subTest(malo):
                mail.outbox.clear()
                Usuario.objects.all().delete()
                self.assertNotContains(self.client.get('/cuenta/registro/', {'next': malo}), 'volverás a la ficha')
                self.client.post('/cuenta/registro/', {**DATOS, 'next': malo})
                self.assertNotIn('next=', mail.outbox[0].body)
