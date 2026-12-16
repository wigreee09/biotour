"""
Pruebas de las reseñas por revisar y la calificación pública (CC-14).

Se ejecutan con:  python manage.py test apps.calidad
"""
from decimal import Decimal

from django.core.cache import cache
from django.test import TestCase, override_settings
from django.urls import reverse

from apps.cuentas.models import Usuario
from apps.panel.servicios import aprobar_solicitud
from apps.panel.tests import crear_solicitud

from .models import Resena
from .resenas import recibir_resena

TOKEN = 'token-de-prueba-reservas'


def crear_formal(admin, nombre='Refugio Volcán Antuco', correo='r@correo.cl', rut='12.345.678-5'):
    return aprobar_solicitud(crear_solicitud(nombre_emprendimiento=nombre, email_contacto=correo,
                                             situacion_tributaria='CON_INICIO', rut_solicitante=rut),
                             admin, 'FORMAL', inicio_verificado=True)


@override_settings(RESERVAS_API_TOKEN=TOKEN)
class ResenasTests(TestCase):

    def setUp(self):
        cache.clear()
        self.admin = Usuario.objects.create_superuser('admin@biotour.cl', 'Admin', 'Antuco2026')
        self.e = crear_formal(self.admin)
        self.client.force_login(self.admin)

    def enviar(self, token=TOKEN, **datos):
        cuerpo = {'id_emprendimiento': self.e.pk, 'id_reserva': 'R-1', 'nombre_viajero': 'Ana',
                  'calificacion': 5, 'comentario': 'Hermoso lugar'}
        cuerpo.update(datos)
        cabeceras = {'HTTP_AUTHORIZATION': f'Bearer {token}'} if token else {}
        return self.client.post(reverse('calidad:api_resenas'), cuerpo, content_type='application/json',
                                **cabeceras)

    def moderar(self, resena, **datos):
        return self.client.post(reverse('calidad:moderar', args=[resena.pk]), datos)

    def test_reservas_envia_resena_y_queda_pendiente(self):
        respuesta = self.enviar()
        self.assertEqual(respuesta.status_code, 201)
        self.assertEqual(Resena.objects.get().estado, 'PENDIENTE')

    def test_sin_token_se_rechaza(self):
        self.assertEqual(self.enviar(token=None).status_code, 403)
        self.assertFalse(Resena.objects.exists())

    def test_calificacion_fuera_de_rango(self):
        self.assertEqual(self.enviar(calificacion=7).status_code, 400)

    def test_la_misma_reserva_no_se_duplica(self):
        self.enviar()
        self.enviar(comentario='Otra vez')
        self.assertEqual(Resena.objects.count(), 1)

    def test_pendiente_no_cuenta_para_la_calificacion(self):
        self.enviar()
        self.e.refresh_from_db()
        self.assertIsNone(self.e.calificacion_promedio)
        self.assertEqual(self.e.total_resenas, 0)

    def test_publicar_actualiza_calificacion_publica(self):
        r1 = recibir_resena(self.e.pk, 'R-1', 'Ana', 5)
        r2 = recibir_resena(self.e.pk, 'R-2', 'Luis', 4)
        self.moderar(r1, accion='publicar')
        self.moderar(r2, accion='publicar')
        self.e.refresh_from_db()
        self.assertEqual(self.e.calificacion_promedio, Decimal('4.5'))
        self.assertEqual(self.e.total_resenas, 2)

    def test_rechazar_exige_motivo_y_no_cuenta(self):
        r = recibir_resena(self.e.pk, 'R-1', 'Ana', 1)
        self.moderar(r, accion='rechazar', motivo='')
        r.refresh_from_db()
        self.assertEqual(r.estado, 'PENDIENTE')
        self.moderar(r, accion='rechazar', motivo='Lenguaje ofensivo')
        r.refresh_from_db()
        self.assertEqual(r.estado, 'RECHAZADA')
        self.e.refresh_from_db()
        self.assertEqual(self.e.total_resenas, 0)

    def test_no_se_modera_dos_veces(self):
        r = recibir_resena(self.e.pk, 'R-1', 'Ana', 5)
        self.moderar(r, accion='publicar')
        self.moderar(r, accion='rechazar', motivo='Cambio de opinión')
        r.refresh_from_db()
        self.assertEqual(r.estado, 'PUBLICADA')

    def test_ficha_muestra_solo_resenas_publicadas(self):
        publicada = recibir_resena(self.e.pk, 'R-1', 'Ana', 5, 'Volveremos pronto')
        recibir_resena(self.e.pk, 'R-2', 'Luis', 2, 'Comentario sin revisar')
        self.moderar(publicada, accion='publicar')
        respuesta = self.client.get(reverse('emprendimientos:ficha', args=[self.e.pk]))
        self.assertContains(respuesta, 'Volveremos pronto')
        self.assertNotContains(respuesta, 'Comentario sin revisar')

    def test_panel_lista_pendientes(self):
        recibir_resena(self.e.pk, 'R-1', 'Ana', 5, 'Muy lindo')
        self.assertContains(self.client.get(reverse('calidad:resenas')), 'Muy lindo')

    def test_viajero_no_puede_moderar(self):
        r = recibir_resena(self.e.pk, 'R-1', 'Ana', 5)
        viajero = Usuario.objects.create_user('v@correo.cl', 'Viajero', 'Antuco2026')
        self.client.force_login(viajero)
        self.assertEqual(self.client.get(reverse('calidad:resenas')).status_code, 403)
        self.moderar(r, accion='publicar')
        r.refresh_from_db()
        self.assertEqual(r.estado, 'PENDIENTE')
