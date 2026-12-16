"""
Pruebas de las estadísticas del portal (HU-06).

Se ejecutan con:  python manage.py test apps.estadisticas
"""
from datetime import timedelta

from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from apps.catalogos.models import Categoria, Comuna
from apps.cuentas.models import Usuario
from apps.panel.servicios import aprobar_solicitud
from apps.panel.tests import crear_solicitud

from .models import RegistroBusqueda, RegistroVisita
from .servicios import registrar_busqueda, registrar_visita, resumen


class EstadisticasTests(TestCase):

    def setUp(self):
        self.admin = Usuario.objects.create_superuser('admin@biotour.cl', 'Admin', 'Antuco2026')
        self.antuco = Comuna.objects.get(nombre='Antuco')
        self.hospedaje = Categoria.objects.get(nombre='Hospedaje')
        self.emp = aprobar_solicitud(crear_solicitud(), self.admin, 'INFORMAL')

    def test_registrar_visita_y_busqueda(self):
        registrar_visita(self.emp, self.antuco, 'es-CL')
        registrar_busqueda(3, comuna=self.antuco, categoria=self.hospedaje, intereses=['Naturaleza'])
        self.assertEqual(RegistroVisita.objects.get().idioma, 'es')
        self.assertEqual(RegistroBusqueda.objects.get().intereses, ['Naturaleza'])

    def test_resumen_cuenta_visitas_y_busquedas(self):
        for _ in range(3):
            registrar_visita(self.emp, self.antuco, 'es')
        registrar_visita(self.emp, self.antuco, 'en')
        registrar_busqueda(2, comuna=self.antuco, intereses=['Naturaleza', 'Gastronomía'])
        registrar_busqueda(0, comuna=self.antuco, intereses=['Naturaleza'])
        datos = resumen(30)
        self.assertEqual(datos['total_visitas'], 4)
        self.assertEqual(datos['top_fichas'][0]['total'], 4)
        self.assertEqual(datos['visitas_por_idioma'][0], {'nombre': 'Español', 'total': 3, 'porcentaje': 75})
        self.assertEqual(datos['total_busquedas'], 2)
        self.assertEqual(datos['porcentaje_sin_resultados'], 50)
        self.assertEqual(datos['intereses_buscados'][0]['nombre'], 'Naturaleza')

    def test_periodo_excluye_datos_antiguos(self):
        antigua = registrar_visita(self.emp, self.antuco, 'es')
        antigua.fecha_hora = timezone.now() - timedelta(days=40)
        antigua.save()
        registrar_visita(self.emp, self.antuco, 'es')
        self.assertEqual(resumen(30)['total_visitas'], 1)
        self.assertEqual(resumen(90)['total_visitas'], 2)

    def test_solicitudes_por_estado_y_modalidad(self):
        crear_solicitud(nombre_emprendimiento='Otra', email_contacto='otra@correo.cl')
        datos = resumen(30)
        estados = {f['nombre']: f['total'] for f in datos['solicitudes_por_estado']}
        self.assertEqual(estados['Aprobada'], 1)
        self.assertEqual(estados['Pendiente'], 1)
        self.assertEqual(datos['aprobadas_informal'], 1)
        self.assertEqual(datos['aprobadas_formal'], 0)

    def test_panel_muestra_estadisticas_al_administrador(self):
        registrar_visita(self.emp, self.antuco, 'es')
        self.client.force_login(self.admin)
        respuesta = self.client.get(reverse('panel:estadisticas:panel') + '?dias=7')
        self.assertContains(respuesta, 'Estadísticas del portal')
        self.assertContains(respuesta, self.emp.nombre)
        self.assertContains(respuesta, 'No incluye ventas')

    def test_periodo_invalido_usa_30_dias(self):
        self.client.force_login(self.admin)
        respuesta = self.client.get(reverse('panel:estadisticas:panel') + '?dias=abc')
        self.assertEqual(respuesta.context['dias'], 30)

    def test_viajero_no_puede_ver_estadisticas(self):
        viajero = Usuario.objects.create_user('v@correo.cl', 'Viajero', 'Antuco2026')
        self.client.force_login(viajero)
        self.assertEqual(self.client.get(reverse('panel:estadisticas:panel')).status_code, 403)

    def test_visitante_es_enviado_al_login(self):
        respuesta = self.client.get(reverse('panel:estadisticas:panel'))
        self.assertEqual(respuesta.status_code, 302)
