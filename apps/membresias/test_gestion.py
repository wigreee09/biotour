"""
Pruebas de la gestión de emprendedores por BioTour (CC-13).

Se ejecutan con:  python manage.py test apps.membresias
"""
from datetime import timedelta

from django.core import mail
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from apps.cuentas.models import Usuario
from apps.emprendimientos.busqueda import buscar
from apps.panel.servicios import aprobar_solicitud
from apps.panel.tests import crear_solicitud


class GestionEmprendedoresTests(TestCase):

    def setUp(self):
        self.admin = Usuario.objects.create_superuser('admin@biotour.cl', 'Admin', 'Antuco2026')
        self.e = aprobar_solicitud(crear_solicitud(), self.admin, 'INFORMAL')
        self.client.force_login(self.admin)

    def accion(self, **datos):
        return self.client.post(reverse('gestion:accion', args=[self.e.pk]), datos)

    def recargar(self):
        self.e.refresh_from_db()
        self.e.suscripcion.refresh_from_db()

    def test_lista_muestra_emprendimientos(self):
        respuesta = self.client.get(reverse('gestion:lista'))
        self.assertContains(respuesta, 'Cabañas del Laja')
        self.assertContains(respuesta, 'En prueba gratis')

    def test_ocultar_lo_saca_del_portal(self):
        self.accion(accion='ocultar', motivo='Pago pendiente')
        self.recargar()
        self.assertEqual(self.e.estado, 'OCULTO')
        self.assertEqual(self.e.suscripcion.estado, 'OCULTA')
        self.assertEqual(self.e.suscripcion.motivo_baja, 'Pago pendiente')
        self.assertEqual(self.e.suscripcion.admin_baja, self.admin)
        self.assertNotIn(self.e, buscar())
        self.assertEqual(self.client.get(f'/emprendimientos/{self.e.pk}/').status_code, 404)

    def test_ocultar_exige_motivo_valido(self):
        self.accion(accion='ocultar', motivo='inventado')
        self.recargar()
        self.assertEqual(self.e.estado, 'PUBLICADO')

    def test_cancelar_suscripcion(self):
        self.accion(accion='cancelar', motivo='Solicitud del emprendedor')
        self.recargar()
        self.assertEqual(self.e.estado, 'DADO_DE_BAJA')
        self.assertEqual(self.e.suscripcion.estado, 'CANCELADA')
        self.assertEqual(self.e.suscripcion.fecha_baja, timezone.localdate())

    def test_reactivar_durante_la_prueba_vuelve_a_en_prueba(self):
        self.accion(accion='ocultar', motivo='Pago pendiente')
        self.accion(accion='reactivar')
        self.recargar()
        self.assertEqual(self.e.estado, 'PUBLICADO')
        self.assertEqual(self.e.suscripcion.estado, 'EN_PRUEBA')
        self.assertIsNone(self.e.suscripcion.motivo_baja)
        self.assertIn(self.e, buscar())

    def test_reactivar_con_prueba_vencida_queda_pago_pendiente(self):
        s = self.e.suscripcion
        s.fecha_inicio_prueba = timezone.localdate() - timedelta(days=30)
        s.fecha_fin_prueba = timezone.localdate() - timedelta(days=15)
        s.save()
        self.accion(accion='ocultar', motivo='Pago pendiente')
        self.accion(accion='reactivar')
        self.recargar()
        self.assertEqual(self.e.suscripcion.estado, 'VENCIDA')

    def test_avisa_por_correo_al_emprendedor(self):
        mail.outbox.clear()
        with self.captureOnCommitCallbacks(execute=True):
            self.accion(accion='ocultar', motivo='Pago pendiente')
        self.assertEqual(mail.outbox[-1].to, ['ana@correo.cl'])
        self.assertIn('Pago pendiente', mail.outbox[-1].body)

    def test_no_se_puede_ocultar_dos_veces(self):
        self.accion(accion='ocultar', motivo='Pago pendiente')
        respuesta = self.accion(accion='ocultar', motivo='Otro')
        self.recargar()
        self.assertEqual(self.e.suscripcion.motivo_baja, 'Pago pendiente')
        self.assertEqual(respuesta.status_code, 302)

    def test_viajero_no_puede_gestionar(self):
        viajero = Usuario.objects.create_user('v@correo.cl', 'Viajero', 'Antuco2026')
        self.client.force_login(viajero)
        self.assertEqual(self.client.get(reverse('gestion:lista')).status_code, 403)
        self.accion(accion='cancelar', motivo='Otro')
        self.recargar()
        self.assertEqual(self.e.estado, 'PUBLICADO')

    def test_ruta_del_menu_del_panel(self):
        self.assertEqual(reverse('gestion:lista'), '/panel/emprendimientos/')
