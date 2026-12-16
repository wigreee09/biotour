"""
Pruebas de "Quiero descubrir" (HU-04).

Se ejecutan con:  python manage.py test apps.emprendimientos
"""
from django.test import TestCase
from django.urls import reverse

from apps.catalogos.models import Comuna, Interes
from apps.cuentas.models import Usuario
from apps.estadisticas.models import RegistroBusqueda
from apps.panel.servicios import aprobar_solicitud
from apps.panel.tests import crear_solicitud

from .descubrir import recomendar
from .models import EstadoEmprendimiento


class DescubrirTests(TestCase):

    def setUp(self):
        admin = Usuario.objects.create_superuser('admin@biotour.cl', 'Admin', 'Antuco2026')
        self.naturaleza = Interes.objects.get(nombre='Naturaleza')
        self.aventura = Interes.objects.get(nombre='Aventura')
        self.gastronomia = Interes.objects.get(nombre='Gastronomía')
        self.cabanas = aprobar_solicitud(crear_solicitud(), admin, 'INFORMAL')
        self.cabanas.intereses.add(self.naturaleza)
        self.refugio = aprobar_solicitud(
            crear_solicitud(nombre_emprendimiento='Refugio Volcán Antuco', email_contacto='r@correo.cl'),
            admin, 'INFORMAL')
        self.refugio.intereses.add(self.naturaleza, self.aventura)
        self.cocina = aprobar_solicitud(
            crear_solicitud(nombre_emprendimiento='Cocina de Campo', email_contacto='c@correo.cl',
                            comuna=Comuna.objects.get(nombre='Quilleco')),
            admin, 'INFORMAL')
        self.cocina.intereses.add(self.gastronomia)

    def test_ordena_por_intereses_en_comun(self):
        resultado = recomendar([self.naturaleza, self.aventura])
        self.assertEqual(resultado[0], self.refugio)
        self.assertEqual(resultado[0].intereses_en_comun, ['Naturaleza', 'Aventura'])
        self.assertNotIn(self.cocina, resultado)

    def test_filtra_por_comuna(self):
        resultado = recomendar([self.naturaleza, self.gastronomia], comuna=Comuna.objects.get(nombre='Quilleco'))
        self.assertEqual(resultado, [self.cocina])

    def test_no_recomienda_ocultos(self):
        self.refugio.estado = EstadoEmprendimiento.OCULTO
        self.refugio.save()
        self.assertNotIn(self.refugio, recomendar([self.aventura]))

    def test_guarda_la_busqueda_para_estadisticas(self):
        recomendar([self.naturaleza], personas=4, presupuesto_max=60000)
        registro = RegistroBusqueda.objects.get()
        self.assertEqual(registro.personas, 4)
        self.assertEqual(registro.presupuesto_max, 60000)
        self.assertEqual(registro.intereses, ['Naturaleza'])

    def test_pagina_con_recomendaciones(self):
        respuesta = self.client.get(reverse('emprendimientos:descubrir'),
                                    {'personas': 3, 'intereses': [self.aventura.pk], 'presupuesto_max': 50000})
        self.assertContains(respuesta, 'Refugio Volcán Antuco')
        self.assertContains(respuesta, 'Recomendado para 3 personas')
        self.assertContains(respuesta, '$50.000')

    def test_exige_al_menos_un_interes(self):
        respuesta = self.client.get(reverse('emprendimientos:descubrir'), {'personas': 2})
        self.assertContains(respuesta, 'Elige al menos un interés')

    def test_personas_fuera_de_rango(self):
        respuesta = self.client.get(reverse('emprendimientos:descubrir'),
                                    {'personas': 0, 'intereses': [self.naturaleza.pk]})
        self.assertNotContains(respuesta, 'Recomendado para')

    def test_menu_tiene_quiero_descubrir(self):
        self.assertContains(self.client.get('/'), reverse('emprendimientos:descubrir'))
