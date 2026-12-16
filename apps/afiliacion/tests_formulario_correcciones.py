"""
Pruebas de la corrección T07: opciones del formulario y textos de los planes.

Se ejecutan con:  python manage.py test apps.afiliacion
"""
from django.test import TestCase
from django.urls import reverse

from .forms import SolicitudAfiliacionForm
from .models import Plan, SituacionTributaria


class FormularioCorreccionesTests(TestCase):

    def test_situacion_tributaria_sin_opcion_vacia(self):
        opciones = [valor for valor, _ in SolicitudAfiliacionForm().fields['situacion_tributaria'].choices]
        self.assertEqual(opciones, list(SituacionTributaria.values))
        self.assertNotContains(self.client.get(reverse('afiliacion:afiliate')), 'name="situacion_tributaria" value=""')

    def test_plan_a_convenir_no_promete_pago_con_mercado_pago(self):
        respuesta = self.client.get(reverse('afiliacion:afiliate'))
        self.assertContains(respuesta, 'Después, el valor se acuerda directamente con BioTour.')
        pagados = Plan.objects.filter(activo=True, precio_mensual__gt=0).count()
        self.assertContains(respuesta, 'Después, pago mensual con Mercado Pago.', count=pagados)
