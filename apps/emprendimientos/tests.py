"""
Pruebas del buscador público de emprendimientos (HU-01).

Se ejecutan con:  python manage.py test apps.emprendimientos
"""
from django.test import TestCase
from django.urls import reverse

from apps.catalogos.models import Categoria, Comuna, Interes
from apps.cuentas.models import Usuario
from apps.panel.servicios import aprobar_solicitud
from apps.panel.tests import crear_solicitud

from .busqueda import buscar
from .models import EstadoEmprendimiento


class BuscadorTests(TestCase):

    def setUp(self):
        self.admin = Usuario.objects.create_superuser('admin@biotour.cl', 'Admin', 'Antuco2026')
        self.antuco = Comuna.objects.get(nombre='Antuco')
        self.quilleco = Comuna.objects.get(nombre='Quilleco')
        self.hospedaje = Categoria.objects.get(nombre='Hospedaje')
        self.naturaleza, self.otro = Interes.objects.all()[:2]

        self.cabanas = aprobar_solicitud(crear_solicitud(), self.admin, 'INFORMAL')
        self.cabanas.intereses.add(self.naturaleza)

        self.refugio = aprobar_solicitud(
            crear_solicitud(nombre_emprendimiento='Refugio Volcán Antuco', email_contacto='r@correo.cl',
                            situacion_tributaria='CON_INICIO', rut_solicitante='12.345.678-5'),
            self.admin, 'FORMAL', inicio_verificado=True)
        self.refugio.intereses.add(self.naturaleza, self.otro)

        otra_categoria = Categoria.objects.exclude(pk=self.hospedaje.pk).first()
        self.tour = aprobar_solicitud(
            crear_solicitud(nombre_emprendimiento='Tour del Laja', email_contacto='t@correo.cl',
                            comuna=self.quilleco, categoria=otra_categoria),
            self.admin, 'INFORMAL')

    def test_sin_filtros_muestra_todos_los_publicados(self):
        self.assertEqual(buscar().count(), 3)

    def test_ocultos_no_aparecen(self):
        self.tour.estado = EstadoEmprendimiento.OCULTO
        self.tour.save()
        self.assertNotIn(self.tour, buscar())

    def test_filtro_por_comuna(self):
        self.assertEqual(list(buscar(comuna=self.quilleco)), [self.tour])

    def test_filtro_por_categoria(self):
        self.assertNotIn(self.tour, buscar(categoria=self.hospedaje))
        self.assertEqual(buscar(categoria=self.hospedaje).count(), 2)

    def test_filtro_por_texto(self):
        self.assertEqual(list(buscar(q='volcán')), [self.refugio])

    def test_solo_reserva_en_linea_muestra_formales(self):
        self.assertEqual(list(buscar(modalidad='FORMAL')), [self.refugio])

    def test_intereses_ordena_por_coincidencias(self):
        resultado = list(buscar(intereses=[self.naturaleza, self.otro]))
        self.assertEqual(resultado[0], self.refugio)
        self.assertIn(self.cabanas, resultado)
        self.assertNotIn(self.tour, resultado)

    def test_filtros_combinados(self):
        self.assertEqual(list(buscar(comuna=self.antuco, intereses=[self.otro])), [self.refugio])

    def test_pagina_publica_con_filtros(self):
        respuesta = self.client.get(reverse('emprendimientos:buscar'), {'comuna': self.quilleco.pk})
        self.assertEqual(respuesta.status_code, 200)
        self.assertContains(respuesta, 'Tour del Laja')
        self.assertNotContains(respuesta, 'Refugio Volcán Antuco')
        self.assertContains(respuesta, '1 resultado')

    def test_etiqueta_formal_e_informal(self):
        respuesta = self.client.get(reverse('emprendimientos:buscar'))
        self.assertContains(respuesta, 'Reserva en línea')
        self.assertContains(respuesta, 'Contacto por WhatsApp')

    def test_sin_resultados_muestra_mensaje(self):
        respuesta = self.client.get(reverse('emprendimientos:buscar'), {'q': 'xyz-no-existe'})
        self.assertContains(respuesta, 'No encontramos emprendimientos')

    def test_filtro_invalido_no_rompe_la_pagina(self):
        respuesta = self.client.get(reverse('emprendimientos:buscar'), {'comuna': '9999'})
        self.assertEqual(respuesta.status_code, 200)