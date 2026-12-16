"""
CC-02: el viajero vuelve a la página que estaba viendo (por ejemplo, una ficha)
después de iniciar sesión.

Se ejecutan con:  python manage.py test apps.cuentas
"""
from django.test import TestCase
from django.urls import reverse

from .models import Usuario


class VolverDespuesDeIniciarSesionTests(TestCase):

    def test_enlace_iniciar_sesion_recuerda_la_pagina_actual(self):
        respuesta = self.client.get('/emprendimientos/?comuna=1')
        login = reverse('cuentas:login')
        self.assertContains(respuesta, f'href="{login}?next=/emprendimientos/%3Fcomuna%3D1"')

    def test_en_la_pagina_de_login_el_enlace_no_lleva_next(self):
        respuesta = self.client.get(reverse('cuentas:login'))
        self.assertNotContains(respuesta, '?next=')

    def test_despues_de_ingresar_vuelve_a_la_pagina_que_estaba_viendo(self):
        u = Usuario.objects.create_user('viajero.cc02@correo.cl', 'Viajero', 'Antuco2026')
        u.correo_verificado = True
        u.save()
        respuesta = self.client.post(reverse('cuentas:login') + '?next=/emprendimientos/7/',
                                     {'username': 'viajero.cc02@correo.cl', 'password': 'Antuco2026',
                                      'next': '/emprendimientos/7/'})
        self.assertRedirects(respuesta, '/emprendimientos/7/', fetch_redirect_response=False)

    def test_no_redirige_a_un_sitio_externo(self):
        u = Usuario.objects.create_user('viajero2.cc02@correo.cl', 'Viajero', 'Antuco2026')
        u.correo_verificado = True
        u.save()
        respuesta = self.client.post(reverse('cuentas:login'),
                                     {'username': 'viajero2.cc02@correo.cl', 'password': 'Antuco2026',
                                      'next': 'https://sitio-falso.com/'})
        self.assertRedirects(respuesta, reverse('portal:inicio'), fetch_redirect_response=False)
