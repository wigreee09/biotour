"""
Pruebas de la alerta de baja calificación (CC-12).

Se ejecutan con:  python manage.py test apps.calidad
"""
from django.core import mail
from django.test import TestCase
from django.urls import reverse

from apps.cuentas.models import Usuario

from .models import SeguimientoCalidad
from .resenas import publicar, recibir_resena
from .tests_resenas import crear_formal


class AlertaBajaCalificacionTests(TestCase):

    def setUp(self):
        self.admin = Usuario.objects.create_superuser('admin@biotour.cl', 'Admin', 'Antuco2026')
        self.e = crear_formal(self.admin)
        self.n = 0

    def resena(self, nota):
        self.n += 1
        r = recibir_resena(self.e.pk, f'R-{self.n}', f'Viajero {self.n}', nota)
        publicar(r, self.admin)
        self.e.refresh_from_db()

    def test_con_pocas_resenas_no_hay_alerta(self):
        for _ in range(4):  # 4 reseñas bajas: todavía no llega al mínimo de 5 (CC-12)
            self.resena(1)
        self.assertFalse(SeguimientoCalidad.objects.exists())

    def test_promedio_bajo_abre_seguimiento_de_30_dias(self):
        for nota in (2, 2, 3, 2, 2):
            self.resena(nota)
        s = SeguimientoCalidad.objects.get()
        self.assertEqual(s.estado, 'EN_SEGUIMIENTO')
        self.assertEqual((s.fecha_limite - s.fecha_inicio).days, 30)

    def test_avisa_a_biotour_y_al_emprendedor(self):
        with self.captureOnCommitCallbacks(execute=True):
            for nota in (1, 2, 2, 1, 2):
                self.resena(nota)
        destinos = mail.outbox[-1].to
        self.assertIn('admin@biotour.cl', destinos)
        self.assertIn('r@correo.cl', destinos)

    def test_no_abre_dos_seguimientos(self):
        for nota in (1, 1, 1, 1, 1, 1):
            self.resena(nota)
        self.assertEqual(SeguimientoCalidad.objects.count(), 1)

    def test_si_el_promedio_sube_se_recupera(self):
        for nota in (1, 2, 2, 1, 2):
            self.resena(nota)
        for _ in range(6):
            self.resena(5)
        self.assertEqual(SeguimientoCalidad.objects.get().estado, 'RECUPERADO')

    def test_panel_marcar_recuperado(self):
        for nota in (1, 2, 2, 1, 2):
            self.resena(nota)
        s = SeguimientoCalidad.objects.get()
        self.client.force_login(self.admin)
        self.assertContains(self.client.get(reverse('calidad:seguimientos')), self.e.nombre)
        self.client.post(reverse('calidad:cerrar_seguimiento', args=[s.pk]),
                         {'accion': 'recuperado', 'observacion': 'Mejoró la atención'})
        s.refresh_from_db()
        self.assertEqual(s.estado, 'RECUPERADO')

    def test_panel_dar_de_baja(self):
        for nota in (1, 2, 2, 1, 2):
            self.resena(nota)
        s = SeguimientoCalidad.objects.get()
        self.client.force_login(self.admin)
        self.client.post(reverse('calidad:cerrar_seguimiento', args=[s.pk]), {'accion': 'baja'})
        s.refresh_from_db()
        self.e.refresh_from_db()
        self.assertEqual(s.estado, 'DADO_DE_BAJA')
        self.assertEqual(self.e.estado, 'DADO_DE_BAJA')
        self.assertEqual(self.e.suscripcion.estado, 'CANCELADA')

    def test_viajero_no_entra_al_panel_de_calidad(self):
        viajero = Usuario.objects.create_user('v@correo.cl', 'Viajero', 'Antuco2026')
        self.client.force_login(viajero)
        self.assertEqual(self.client.get(reverse('calidad:seguimientos')).status_code, 403)
