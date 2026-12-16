"""
Pruebas del contenido del portal (HU-05).

Se ejecutan con:  python manage.py test apps.contenido
"""
import base64
import shutil
import tempfile
from datetime import timedelta

from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils import timezone

from apps.catalogos.models import Comuna
from apps.cuentas.models import Usuario
from apps.panel.servicios import aprobar_solicitud
from apps.panel.tests import crear_solicitud

from .models import ContenidoPortal, Evento
from .servicios import destacados, proximos_eventos

MEDIA_TEMPORAL = tempfile.mkdtemp()
# Imagen PNG mínima válida (1x1 píxel) para simular una foto.
PNG = base64.b64decode('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNkYAAAAAYAAjCB0C8AAAAASUVORK5CYII=')


@override_settings(MEDIA_ROOT=MEDIA_TEMPORAL, STORAGES={
    'default': {'BACKEND': 'django.core.files.storage.FileSystemStorage'},
    'staticfiles': {'BACKEND': 'django.contrib.staticfiles.storage.StaticFilesStorage'}})
class ContenidoPortalTests(TestCase):

    @classmethod
    def tearDownClass(cls):
        super().tearDownClass()
        shutil.rmtree(MEDIA_TEMPORAL, ignore_errors=True)

    def setUp(self):
        self.admin = Usuario.objects.create_superuser('admin@biotour.cl', 'Admin', 'Antuco2026')
        self.antuco = Comuna.objects.get(nombre='Antuco')
        self.e = aprobar_solicitud(crear_solicitud(), self.admin, 'INFORMAL')
        self.client.force_login(self.admin)

    def test_destacar_emprendimiento_aparece_en_la_portada(self):
        self.client.post(reverse('contenido:alternar_destacado', args=[self.e.pk]))
        self.assertEqual(destacados(), [self.e])
        self.client.logout()
        self.assertContains(self.client.get('/'), 'Cabañas del Laja')

    def test_solo_eventos_publicados_y_vigentes(self):
        hoy = timezone.localdate()
        vigente = Evento.objects.create(comuna=self.antuco, titulo='Fiesta de la Nieve',
                                        fecha_inicio=hoy + timedelta(days=5), publicado=True)
        Evento.objects.create(comuna=self.antuco, titulo='Borrador', fecha_inicio=hoy + timedelta(days=5))
        Evento.objects.create(comuna=self.antuco, titulo='Pasado', fecha_inicio=hoy - timedelta(days=10),
                              fecha_fin=hoy - timedelta(days=9), publicado=True)
        self.assertEqual(proximos_eventos(), [vigente])

    def test_crear_evento_desde_el_panel(self):
        hoy = timezone.localdate()
        self.client.post(reverse('contenido:panel'), {
            'formulario': 'evento', 'e-titulo': 'Trekking Laguna del Laja', 'e-comuna': self.antuco.pk,
            'e-fecha_inicio': hoy + timedelta(days=3), 'e-publicado': 'on'})
        self.assertTrue(Evento.objects.filter(titulo='Trekking Laguna del Laja', publicado=True).exists())
        self.client.logout()
        self.assertContains(self.client.get('/'), 'Trekking Laguna del Laja')

    def test_evento_con_fechas_invertidas_no_se_guarda(self):
        hoy = timezone.localdate()
        self.client.post(reverse('contenido:panel'), {
            'formulario': 'evento', 'e-titulo': 'Mal', 'e-comuna': self.antuco.pk,
            'e-fecha_inicio': hoy + timedelta(days=5), 'e-fecha_fin': hoy + timedelta(days=1)})
        self.assertFalse(Evento.objects.exists())

    def test_subir_foto_de_portada(self):
        foto = SimpleUploadedFile('portada.png', PNG, content_type='image/png')
        self.client.post(reverse('contenido:panel'), {
            'formulario': 'contenido', 'c-seccion': 'PORTADA', 'c-tipo': 'FOTO', 'c-archivo': foto,
            'c-titulo': 'Volcán Antuco', 'c-orden': 0})
        contenido = ContenidoPortal.objects.get()
        self.assertTrue(contenido.archivo.name.startswith('portal/'))
        self.client.logout()
        self.assertContains(self.client.get('/'), contenido.archivo.url)

    def test_archivo_no_permitido_se_rechaza(self):
        archivo = SimpleUploadedFile('virus.exe', b'MZ...', content_type='application/octet-stream')
        self.client.post(reverse('contenido:panel'), {
            'formulario': 'contenido', 'c-seccion': 'PORTADA', 'c-tipo': 'FOTO', 'c-archivo': archivo,
            'c-orden': 0})
        self.assertFalse(ContenidoPortal.objects.exists())

    def test_ocultar_archivo_de_portada(self):
        c = ContenidoPortal.objects.create(seccion='PORTADA', tipo='FOTO', archivo='portal/x.png')
        self.client.post(reverse('contenido:alternar_contenido', args=[c.pk]))
        c.refresh_from_db()
        self.assertFalse(c.activo)

    def test_portada_sin_contenido_igual_funciona(self):
        self.client.logout()
        respuesta = self.client.get('/')
        self.assertEqual(respuesta.status_code, 200)
        self.assertContains(respuesta, 'Descubre el Biobío')

    def test_viajero_no_puede_entrar_al_panel_de_contenido(self):
        viajero = Usuario.objects.create_user('v@correo.cl', 'Viajero', 'Antuco2026')
        self.client.force_login(viajero)
        self.assertEqual(self.client.get(reverse('contenido:panel')).status_code, 403)
