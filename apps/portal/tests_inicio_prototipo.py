"""El inicio sigue el prototipo aprobado: buscador, «¿Qué te mueve?», destinos, emprendimientos, eventos y afiliación."""
from django.test import TestCase
from django.urls import reverse

from apps.contenido.servicios import emprendimientos_portada
from apps.cuentas.models import Usuario
from apps.panel.servicios import aprobar_solicitud
from apps.panel.tests import crear_solicitud


class InicioPrototipoTests(TestCase):

    def test_inicio_muestra_las_secciones_del_prototipo(self):
        r = self.client.get(reverse('portal:inicio'))
        for texto in ('¿Qué quieres hacer?', 'Cualquier presupuesto', '¿Qué te mueve?', 'Descubrir experiencias',
                      'Destinos de la provincia', 'Antuco', '¿Tienes un emprendimiento turístico?'):
            self.assertContains(r, texto)
        self.assertContains(r, 'action="/emprendimientos/descubrir/"')

    def test_inicio_traducido(self):
        self.client.post(reverse('set_language'), {'language': 'en', 'next': '/'})
        r = self.client.get(reverse('portal:inicio'))
        for texto in ('What moves you?', 'Any budget', 'Nature', 'Do you run a tourism business?'):
            self.assertContains(r, texto)
        self.assertNotContains(r, '<h2>¿Qué te mueve?</h2>')

    def test_los_destacados_van_primero_y_se_completa_con_otros_publicados(self):
        admin = Usuario.objects.create_superuser('admin@biotour.cl', 'Admin', 'Antuco2026')
        comun = aprobar_solicitud(crear_solicitud(), admin, 'INFORMAL')
        destacado = aprobar_solicitud(crear_solicitud(nombre_emprendimiento='Zorzal', email_contacto='z@correo.cl'),
                                      admin, 'INFORMAL')
        oculto = aprobar_solicitud(crear_solicitud(nombre_emprendimiento='Oculto', email_contacto='o@correo.cl'),
                                   admin, 'INFORMAL')
        destacado.destacado, oculto.estado = True, 'OCULTO'
        destacado.save()
        oculto.save()
        self.assertEqual(emprendimientos_portada(), [destacado, comun])
