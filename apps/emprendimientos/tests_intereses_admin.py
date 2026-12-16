"""
Pruebas de la corrección T16: el administrador puede asignar intereses a un emprendimiento.

Se ejecutan con:  python manage.py test apps.emprendimientos
"""
from django.test import TestCase

from apps.catalogos.models import Interes
from apps.cuentas.models import Usuario
from apps.panel.servicios import aprobar_solicitud
from apps.panel.tests import crear_solicitud

from .descubrir import recomendar
from .models import EmprendimientoInteres


class InteresesAdminTests(TestCase):

    def setUp(self):
        self.admin = Usuario.objects.create_superuser('admin@biotour.cl', 'Admin', 'Antuco2026')
        self.cabanas = aprobar_solicitud(crear_solicitud(), self.admin, 'INFORMAL')
        self.client.login(username='admin@biotour.cl', password='Antuco2026')
        self.url = f'/admin-django/emprendimientos/emprendimiento/{self.cabanas.pk}/change/'

    def test_la_ficha_del_admin_muestra_la_seccion_de_intereses(self):
        respuesta = self.client.get(self.url)
        self.assertEqual(respuesta.status_code, 200)
        self.assertContains(respuesta, 'emprendimientointeres_set-TOTAL_FORMS')

    def test_interes_asignado_sirve_para_quiero_descubrir(self):
        naturaleza = Interes.objects.get(nombre='Naturaleza')
        EmprendimientoInteres.objects.create(emprendimiento=self.cabanas, interes=naturaleza)
        self.assertEqual(recomendar([naturaleza]), [self.cabanas])
