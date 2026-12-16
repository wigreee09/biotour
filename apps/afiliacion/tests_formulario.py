"""
Pruebas del formulario público de afiliación con elección de plan (HU-02).

Se ejecutan con:  python manage.py test apps.afiliacion
"""
from django.core import mail
from django.test import TestCase
from django.urls import reverse

from apps.catalogos.models import Categoria, Comuna
from apps.cuentas.models import Usuario

from .models import Plan, SolicitudAfiliacion


class FormularioAfiliacionTests(TestCase):

    def setUp(self):
        Usuario.objects.create_superuser('admin@biotour.cl', 'Admin', 'Antuco2026')
        self.url = reverse('afiliacion:afiliate')

    def datos(self, **cambios):
        d = {
            'plan': Plan.objects.get(codigo='P1').pk, 'situacion_tributaria': 'CON_INICIO',
            'tipo_persona': 'NATURAL', 'rut_solicitante': '12.345.678-5', 'nombre_responsable': 'Ana Rojas',
            'nombre_emprendimiento': 'Cabañas del Laja', 'categoria': Categoria.objects.get(nombre='Hospedaje').pk,
            'comuna': Comuna.objects.get(nombre='Antuco').pk, 'direccion_exacta': 'Camino Antuco km 20',
            'telefono_privado': '+56 9 1111 1111', 'whatsapp': '', 'email_contacto': 'Ana@Correo.cl',
            'registro_sernatur': '', 'descripcion_propuesta': 'Cabañas junto al río',
            'acepta_terminos': 'on', 'acepta_compromiso_calidad': 'on',
        }
        d.update(cambios)
        return d

    def test_pagina_muestra_los_tres_planes(self):
        respuesta = self.client.get(self.url)
        for nombre in ('Presencia Digital', 'Impulso BioTour', 'BioTour a tu Medida'):
            self.assertContains(respuesta, nombre)
        self.assertContains(respuesta, '$24.990')
        self.assertContains(respuesta, 'A convenir')
        self.assertContains(respuesta, 'días de prueba gratis')

    def test_solicitud_valida_queda_pendiente(self):
        respuesta = self.client.post(self.url, self.datos())
        self.assertRedirects(respuesta, reverse('afiliacion:enviada'))
        s = SolicitudAfiliacion.objects.get()
        self.assertEqual(s.estado, 'PENDIENTE')
        self.assertEqual(s.email_contacto, 'ana@correo.cl')
        self.assertEqual(s.plan.codigo, 'P1')

    def test_envia_correo_al_emprendedor_y_a_biotour(self):
        with self.captureOnCommitCallbacks(execute=True):
            self.client.post(self.url, self.datos())
        destinatarios = [m.to[0] for m in mail.outbox]
        self.assertIn('ana@correo.cl', destinatarios)
        self.assertIn('admin@biotour.cl', destinatarios)

    def test_rut_invalido_se_rechaza(self):
        self.client.post(self.url, self.datos(rut_solicitante='12.345.678-9'))
        self.assertFalse(SolicitudAfiliacion.objects.exists())

    def test_sin_inicio_exige_whatsapp(self):
        respuesta = self.client.post(self.url, self.datos(situacion_tributaria='SIN_INICIO'))
        self.assertContains(respuesta, 'contactarán por WhatsApp')
        self.client.post(self.url, self.datos(situacion_tributaria='SIN_INICIO', whatsapp='+56 9 2222 2222'))
        self.assertEqual(SolicitudAfiliacion.objects.get().situacion_tributaria, 'SIN_INICIO')

    def test_debe_aceptar_terminos_y_compromiso(self):
        datos = self.datos()
        datos.pop('acepta_compromiso_calidad')
        self.client.post(self.url, datos)
        self.assertFalse(SolicitudAfiliacion.objects.exists())

    def test_no_permite_dos_solicitudes_en_revision_con_el_mismo_correo(self):
        self.client.post(self.url, self.datos())
        respuesta = self.client.post(self.url, self.datos(rut_solicitante='11.111.111-1'))
        self.assertContains(respuesta, 'Ya tienes una solicitud en revisión')
        self.assertEqual(SolicitudAfiliacion.objects.count(), 1)

    def test_no_permite_dos_solicitudes_en_revision_con_el_mismo_rut(self):
        self.client.post(self.url, self.datos())
        respuesta = self.client.post(self.url, self.datos(email_contacto='otra@correo.cl',
                                                          rut_solicitante='12345678-5'))
        self.assertContains(respuesta, 'Ya hay una solicitud en revisión con este RUT')

    def test_telefono_no_chileno_se_rechaza(self):
        self.client.post(self.url, self.datos(telefono_privado='123'))
        self.assertFalse(SolicitudAfiliacion.objects.exists())

    def test_pagina_de_confirmacion_sin_solicitud_vuelve_al_formulario(self):
        self.assertRedirects(self.client.get(reverse('afiliacion:enviada')), self.url)

    def test_menu_tiene_enlace_afiliate(self):
        self.assertContains(self.client.get('/'), self.url)
