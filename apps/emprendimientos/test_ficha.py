"""
Pruebas de la ficha pública del emprendimiento (HU-03).

Se ejecutan con:  python manage.py test apps.emprendimientos
"""
from django.test import TestCase, override_settings
from django.urls import reverse

from apps.catalogos.models import Interes, PoliticaCancelacion
from apps.cuentas.models import Usuario
from apps.panel.servicios import aprobar_solicitud
from apps.panel.tests import crear_solicitud

from .models import EstadoEmprendimiento


class FichaPublicaTests(TestCase):

    def setUp(self):
        admin = Usuario.objects.create_superuser('admin@biotour.cl', 'Admin', 'Antuco2026')
        self.informal = aprobar_solicitud(crear_solicitud(), admin, 'INFORMAL')
        self.formal = aprobar_solicitud(
            crear_solicitud(nombre_emprendimiento='Refugio Volcán Antuco', email_contacto='r@correo.cl',
                            situacion_tributaria='CON_INICIO', rut_solicitante='12.345.678-5'),
            admin, 'FORMAL', inicio_verificado=True)
        self.formal.formal.politica = PoliticaCancelacion.objects.get(nombre='Moderada')
        self.formal.formal.save()
        self.formal.intereses.add(Interes.objects.first())

    def ver(self, emprendimiento):
        return self.client.get(reverse('emprendimientos:ficha', args=[emprendimiento.pk]))

    def test_ficha_informal_muestra_whatsapp_y_no_reservas(self):
        respuesta = self.ver(self.informal)
        self.assertEqual(respuesta.status_code, 200)
        self.assertContains(respuesta, 'Escribir por WhatsApp')
        self.assertContains(respuesta, 'https://wa.me/56922222222')
        self.assertNotContains(respuesta, 'Política de cancelación')
        self.assertNotContains(respuesta, 'reservar')

    def test_ficha_formal_muestra_politica_y_no_whatsapp(self):
        respuesta = self.ver(self.formal)
        self.assertContains(respuesta, 'Política de cancelación: Moderada')
        self.assertContains(respuesta, '50 % de reembolso')
        self.assertNotContains(respuesta, 'wa.me')

    @override_settings(RESERVAS_URL='https://reservas.biotour.cl')
    def test_ficha_formal_enlaza_al_modulo_de_reservas(self):
        respuesta = self.ver(self.formal)
        self.assertContains(respuesta, f'https://reservas.biotour.cl/emprendimientos/{self.formal.pk}/')

    def test_muestra_intereses(self):
        respuesta = self.ver(self.formal)
        self.assertContains(respuesta, Interes.objects.first().nombre)

    def test_sin_fotos_muestra_mensaje(self):
        self.assertContains(self.ver(self.informal), 'Pronto agregaremos fotos')

    def test_emprendimiento_oculto_da_404(self):
        self.informal.estado = EstadoEmprendimiento.OCULTO
        self.informal.save()
        self.assertEqual(self.ver(self.informal).status_code, 404)

    def test_emprendimiento_inexistente_da_404(self):
        self.assertEqual(self.client.get(reverse('emprendimientos:ficha', args=[99999])).status_code, 404)

    def test_buscador_enlaza_a_la_ficha(self):
        respuesta = self.client.get(reverse('emprendimientos:buscar'))
        self.assertContains(respuesta, f'/emprendimientos/{self.formal.pk}/')