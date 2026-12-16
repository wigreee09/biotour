"""
Pruebas unitarias del módulo Cuentas.

Se ejecutan con:  python manage.py test apps.cuentas
"""
from django.core.exceptions import PermissionDenied, ValidationError
from django.http import HttpResponse
from django.test import RequestFactory, TestCase
from django.contrib.auth.models import AnonymousUser

from .models import Rol, Usuario
from .permisos import solo_administrador
from .validadores import normalizar_rut, validar_rut, validar_telefono_chile


class ValidacionRutTests(TestCase):
    """CP-U01: el RUT se valida con el algoritmo de módulo 11."""

    def test_rut_valido_con_y_sin_puntos(self):
        for rut in ['11.111.111-1', '11111111-1', '12345678-5', '7.654.321-6']:
            validar_rut(rut)  # no debe lanzar error

    def test_rut_con_k_minuscula(self):
        validar_rut('10.000.013-k')

    def test_rut_con_digito_verificador_incorrecto(self):
        with self.assertRaises(ValidationError):
            validar_rut('11.111.111-2')

    def test_rut_con_formato_invalido(self):
        for rut in ['', 'abc', '123', '11111111']:
            with self.assertRaises(ValidationError):
                validar_rut(rut)

    def test_normalizar_rut(self):
        self.assertEqual(normalizar_rut('11.111.111-1'), '11111111-1')
        self.assertEqual(normalizar_rut('10000013k'), '10000013-K')


class ValidacionTelefonoTests(TestCase):
    """CP-U02: el celular debe tener formato chileno."""

    def test_telefonos_validos(self):
        for tel in ['+56 9 1234 5678', '+56912345678', '56912345678']:
            validar_telefono_chile(tel)

    def test_telefonos_invalidos(self):
        for tel in ['12345678', '+56 2 2123 4567', '+54 9 1234 5678', '']:
            with self.assertRaises(ValidationError):
                validar_telefono_chile(tel)


class UsuarioTests(TestCase):
    """CP-U03 y CP-U04: creación de usuarios, cifrado de contraseña y roles."""

    def test_contrasena_se_guarda_cifrada_con_argon2(self):
        u = Usuario.objects.create_user('viajero@correo.cl', 'Viajero', 'Antuco2026')
        self.assertTrue(u.password.startswith('argon2'))
        self.assertNotIn('Antuco2026', u.password)
        self.assertTrue(u.check_password('Antuco2026'))

    def test_usuario_nuevo_es_viajero_por_defecto(self):
        u = Usuario.objects.create_user('nuevo@correo.cl', 'Nuevo', 'Antuco2026')
        self.assertEqual(u.rol, Rol.VIAJERO)
        self.assertFalse(u.is_staff)

    def test_superusuario_es_administrador(self):
        u = Usuario.objects.create_superuser('admin@biotour.cl', 'Admin', 'Antuco2026')
        self.assertEqual(u.rol, Rol.ADMINISTRADOR)
        self.assertTrue(u.is_staff)
        self.assertTrue(u.has_perm('cualquier.permiso'))

    def test_correo_se_guarda_en_minusculas(self):
        u = Usuario.objects.create_user('Ana.Perez@Correo.CL', 'Ana', 'Antuco2026')
        self.assertEqual(u.email, 'ana.perez@correo.cl')


class InicioSesionTests(TestCase):
    """CP-U05: un usuario bloqueado no puede iniciar sesión."""

    def setUp(self):
        self.usuario = Usuario.objects.create_user('ana@correo.cl', 'Ana', 'Antuco2026')

    def test_inicio_de_sesion_correcto(self):
        ok = self.client.login(username='ana@correo.cl', password='Antuco2026')
        self.assertTrue(ok)

    def test_contrasena_incorrecta(self):
        ok = self.client.login(username='ana@correo.cl', password='otraClave99')
        self.assertFalse(ok)

    def test_usuario_bloqueado_no_ingresa(self):
        self.usuario.bloqueado = True
        self.usuario.motivo_bloqueo = 'Prueba'
        self.usuario.save()
        ok = self.client.login(username='ana@correo.cl', password='Antuco2026')
        self.assertFalse(ok)


class ControlDeAccesoTests(TestCase):
    """CP-U06: el panel de BioTour solo deja entrar al administrador (verificado en el servidor)."""

    def setUp(self):
        self.factory = RequestFactory()

        @solo_administrador
        def vista_panel(request):
            return HttpResponse('panel')

        self.vista = vista_panel

    def test_visitante_sin_sesion_es_enviado_al_login(self):
        request = self.factory.get('/panel/')
        request.user = AnonymousUser()
        respuesta = self.vista(request)
        self.assertEqual(respuesta.status_code, 302)
        self.assertIn('/cuenta/ingresar/', respuesta['Location'])

    def test_viajero_recibe_acceso_denegado(self):
        request = self.factory.get('/panel/')
        request.user = Usuario.objects.create_user('v@correo.cl', 'Viajero', 'Antuco2026')
        with self.assertRaises(PermissionDenied):
            self.vista(request)

    def test_administrador_puede_entrar(self):
        request = self.factory.get('/panel/')
        request.user = Usuario.objects.create_superuser('a@biotour.cl', 'Admin', 'Antuco2026')
        self.assertEqual(self.vista(request).status_code, 200)