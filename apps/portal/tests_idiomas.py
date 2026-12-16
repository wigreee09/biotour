"""Pruebas de idiomas del portal público: español, inglés y portugués (T15)."""
from django.test import TestCase
from django.urls import reverse

from apps.cuentas.models import Rol, Usuario


class IdiomasPortalTests(TestCase):
    def cambiar_idioma(self, codigo, siguiente='/'):
        return self.client.post(reverse('set_language'), {'language': codigo, 'next': siguiente})

    def test_portal_en_espanol_por_defecto(self):
        respuesta = self.client.get(reverse('portal:inicio'))
        self.assertContains(respuesta, '<html lang="es">')
        self.assertContains(respuesta, 'Descubre el Biobío')
        self.assertContains(respuesta, 'Quiero descubrir')

    def test_selector_muestra_los_tres_idiomas(self):
        respuesta = self.client.get(reverse('portal:inicio'))
        for codigo, nombre in (('es', 'Español'), ('en', 'English'), ('pt', 'Português')):
            self.assertContains(respuesta, f'value="{codigo}"')
            self.assertContains(respuesta, f'aria-label="{nombre}"')
            self.assertContains(respuesta, f'bandera-{codigo}')

    def test_bandera_del_idioma_actual_queda_marcada(self):
        self.cambiar_idioma('pt')
        pagina = self.client.get(reverse('portal:inicio'))
        self.assertContains(pagina, 'class="bandera-pt activo"')
        self.assertNotContains(pagina, 'class="bandera-es activo"')

    def test_cambiar_a_ingles(self):
        respuesta = self.cambiar_idioma('en')
        self.assertRedirects(respuesta, '/', fetch_redirect_response=False)
        pagina = self.client.get(reverse('portal:inicio'))
        self.assertContains(pagina, '<html lang="en">')
        self.assertContains(pagina, 'Discover Biobío')
        self.assertContains(pagina, 'Explore')
        self.assertNotContains(pagina, 'Descubre el Biobío')

    def test_cambiar_a_portugues(self):
        self.cambiar_idioma('pt')
        pagina = self.client.get(reverse('portal:inicio'))
        self.assertContains(pagina, '<html lang="pt">')
        self.assertContains(pagina, 'Descubra o Biobío')
        self.assertContains(pagina, 'Quero descobrir')

    def test_vuelve_a_la_misma_pagina(self):
        respuesta = self.cambiar_idioma('en', siguiente='/emprendimientos/')
        self.assertRedirects(respuesta, '/emprendimientos/', fetch_redirect_response=False)
        self.assertContains(self.client.get('/emprendimientos/'), 'Explore Biobío')

    def test_idioma_no_soportado_queda_en_espanol(self):
        self.cambiar_idioma('fr')
        self.assertContains(self.client.get(reverse('portal:inicio')), 'Descubre el Biobío')

    def test_no_redirige_a_sitios_externos(self):
        respuesta = self.cambiar_idioma('en', siguiente='https://sitio-externo.com/')
        self.assertEqual(respuesta.status_code, 302)
        self.assertNotIn('sitio-externo', respuesta['Location'])

    def test_formularios_traducidos(self):
        self.cambiar_idioma('en')
        self.assertContains(self.client.get(reverse('emprendimientos:descubrir')), 'How many people are traveling?')
        self.assertContains(self.client.get(reverse('cuentas:registro')), 'Create your traveler account')
        self.cambiar_idioma('pt')
        self.assertContains(self.client.get(reverse('cuentas:login')), 'Ainda não tem conta?')


class BienvenidaTests(TestCase):
    def setUp(self):
        self.viajero = Usuario.objects.create_user(email='viajera@correo.cl', nombre='Ana Rojas', password='Clave.Segura26',
                                                    rol=Rol.VIAJERO, correo_verificado=True)

    def test_mensaje_de_bienvenida_al_ingresar(self):
        respuesta = self.client.post(reverse('cuentas:login'),
                                     {'username': 'viajera@correo.cl', 'password': 'Clave.Segura26'}, follow=True)
        self.assertContains(respuesta, '¡Hola, Ana Rojas! Te damos la bienvenida a BioTour.')

    def test_bienvenida_en_ingles(self):
        self.client.post(reverse('set_language'), {'language': 'en', 'next': '/'})
        respuesta = self.client.post(reverse('cuentas:login'),
                                     {'username': 'viajera@correo.cl', 'password': 'Clave.Segura26'}, follow=True)
        self.assertContains(respuesta, 'Hi, Ana Rojas! Welcome to BioTour.')
