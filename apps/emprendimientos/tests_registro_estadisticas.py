"""
Pruebas de la corrección T13: la ficha y el buscador alimentan las estadísticas.

Se ejecutan con:  python manage.py test apps.emprendimientos
"""
from django.test import TestCase
from django.urls import reverse

from apps.catalogos.models import Comuna
from apps.cuentas.models import Usuario
from apps.estadisticas.models import RegistroBusqueda, RegistroVisita
from apps.panel.servicios import aprobar_solicitud
from apps.panel.tests import crear_solicitud


class RegistroEstadisticasTests(TestCase):

    def setUp(self):
        admin = Usuario.objects.create_superuser('admin@biotour.cl', 'Admin', 'Antuco2026')
        self.cabanas = aprobar_solicitud(crear_solicitud(), admin, 'INFORMAL')

    def test_abrir_la_ficha_registra_una_visita(self):
        self.client.get(reverse('emprendimientos:ficha', args=[self.cabanas.pk]))
        visita = RegistroVisita.objects.get()
        self.assertEqual(visita.emprendimiento, self.cabanas)
        self.assertEqual(visita.comuna, self.cabanas.comuna)
        self.assertEqual(visita.idioma, 'es')

    def test_ficha_inexistente_no_registra_visita(self):
        self.client.get(reverse('emprendimientos:ficha', args=[99999]))
        self.assertEqual(RegistroVisita.objects.count(), 0)

    def test_buscar_con_filtros_registra_la_busqueda(self):
        antuco = Comuna.objects.get(nombre='Antuco')
        self.client.get(reverse('emprendimientos:buscar'), {'comuna': antuco.pk})
        busqueda = RegistroBusqueda.objects.get()
        self.assertEqual(busqueda.comuna, antuco)
        self.assertEqual(busqueda.cantidad_resultados, 1)

    def test_abrir_explorar_sin_filtros_no_cuenta_como_busqueda(self):
        self.client.get(reverse('emprendimientos:buscar'))
        self.assertEqual(RegistroBusqueda.objects.count(), 0)

    def test_cambiar_de_pagina_no_suma_otra_busqueda(self):
        self.client.get(reverse('emprendimientos:buscar'), {'q': 'Caba', 'pagina': 2})
        self.assertEqual(RegistroBusqueda.objects.count(), 0)

    def test_las_visitas_aparecen_en_el_panel_de_estadisticas(self):
        self.client.get(reverse('emprendimientos:ficha', args=[self.cabanas.pk]))
        self.client.login(username='admin@biotour.cl', password='Antuco2026')
        respuesta = self.client.get('/panel/estadisticas/')
        self.assertContains(respuesta, self.cabanas.nombre)
