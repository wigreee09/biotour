"""
Pruebas del panel de revisión de solicitudes de afiliación.

Se ejecutan con:  python manage.py test apps.panel
"""
from django.core import mail
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from apps.afiliacion.models import EnlaceCorreccion, Plan, SolicitudAfiliacion
from apps.catalogos.models import Categoria, Comuna
from apps.cuentas.models import Usuario
from apps.emprendimientos.models import Emprendimiento


def crear_solicitud(**cambios):
    datos = dict(
        comuna=Comuna.objects.get(nombre='Antuco'), categoria=Categoria.objects.get(nombre='Hospedaje'),
        plan=Plan.objects.get(codigo='P1'), situacion_tributaria='SIN_INICIO', tipo_persona='NATURAL',
        rut_solicitante='11.111.111-1', nombre_responsable='Ana Rojas', nombre_emprendimiento='Cabañas del Laja',
        telefono_privado='+56 9 1111 1111', whatsapp='+56 9 2222 2222', email_contacto='ana@correo.cl',
        direccion_exacta='Camino Antuco km 20', descripcion_propuesta='Cabañas junto al río Laja',
        acepta_terminos=True, acepta_compromiso_calidad=True)
    datos.update(cambios)
    return SolicitudAfiliacion.objects.create(**datos)


class RevisionSolicitudesTests(TestCase):

    def setUp(self):
        self.admin = Usuario.objects.create_superuser('admin@biotour.cl', 'Admin', 'Antuco2026')
        self.client.force_login(self.admin)

    def resolver(self, solicitud, **datos):
        return self.client.post(reverse('panel:solicitud_resolver', args=[solicitud.pk]), datos)

    def test_lista_muestra_solicitudes_por_revisar(self):
        crear_solicitud()
        respuesta = self.client.get(reverse('panel:solicitudes'))
        self.assertContains(respuesta, 'Cabañas del Laja')

    def test_aprobar_informal_crea_perfil_whatsapp_y_prueba_gratis(self):
        s = crear_solicitud()
        self.resolver(s, accion='aprobar_informal')
        s.refresh_from_db()
        self.assertEqual(s.estado, 'APROBADA')
        self.assertEqual(s.modalidad_aprobada, 'INFORMAL')
        emp = Emprendimiento.objects.get(solicitud=s)
        self.assertEqual(emp.tipo_formalizacion, 'INFORMAL')
        self.assertTrue(hasattr(emp, 'informal'))
        self.assertFalse(hasattr(emp, 'formal'))
        self.assertEqual(emp.suscripcion.estado, 'EN_PRUEBA')
        self.assertEqual((emp.suscripcion.fecha_fin_prueba - timezone.localdate()).days, 15)
        self.assertEqual(emp.emprendedor.rol, 'EMPRENDEDOR')
        self.assertFalse(emp.emprendedor.has_usable_password())

    def test_aprobar_formal_exige_inicio_de_actividades(self):
        s = crear_solicitud(situacion_tributaria='SIN_INICIO')
        self.resolver(s, accion='aprobar_formal', inicio_verificado='on')
        s.refresh_from_db()
        self.assertEqual(s.estado, 'PENDIENTE')
        self.assertFalse(Emprendimiento.objects.filter(solicitud=s).exists())

    def test_aprobar_formal_exige_verificacion_en_sii(self):
        s = crear_solicitud(situacion_tributaria='CON_INICIO')
        self.resolver(s, accion='aprobar_formal')            # sin marcar la casilla
        s.refresh_from_db()
        self.assertEqual(s.estado, 'PENDIENTE')

    def test_aprobar_formal_con_verificacion(self):
        s = crear_solicitud(situacion_tributaria='CON_INICIO')
        self.resolver(s, accion='aprobar_formal', inicio_verificado='on')
        emp = Emprendimiento.objects.get(solicitud=s)
        self.assertEqual(emp.tipo_formalizacion, 'FORMAL')
        self.assertTrue(emp.formal.inicio_actividades_verificado)
        self.assertEqual(emp.formal.rut, '11111111-1')
        self.assertEqual(emp.formal.admin_verificador, self.admin)

    def test_aprobacion_envia_correo_con_enlace_para_crear_clave(self):
        s = crear_solicitud()
        with self.captureOnCommitCallbacks(execute=True):
            self.resolver(s, accion='aprobar_informal')
        self.assertEqual(len(mail.outbox), 1)
        self.assertIn('/cuenta/crear-clave/', mail.outbox[0].body)
        self.assertIn('INFORMAL', mail.outbox[0].body)

    def test_observar_crea_enlace_y_desactiva_el_anterior(self):
        s = crear_solicitud()
        anterior = EnlaceCorreccion.objects.create(solicitud=s)
        self.resolver(s, accion='observar', campos=['rut_solicitante', 'whatsapp'],
                      motivo='El RUT no coincide con el documento enviado.')
        s.refresh_from_db()
        anterior.refresh_from_db()
        self.assertEqual(s.estado, 'OBSERVADA')
        self.assertEqual(s.campos_observados, ['rut_solicitante', 'whatsapp'])
        self.assertTrue(anterior.desactivado)
        self.assertEqual(s.enlaces.filter(desactivado=False, usado=False).count(), 1)

    def test_rechazar_exige_motivo(self):
        s = crear_solicitud()
        self.resolver(s, accion='rechazar', motivo='corto')
        s.refresh_from_db()
        self.assertEqual(s.estado, 'PENDIENTE')

    def test_rechazar_con_motivo(self):
        s = crear_solicitud()
        self.resolver(s, accion='rechazar', motivo='La actividad no corresponde a turismo rural.')
        s.refresh_from_db()
        self.assertEqual(s.estado, 'RECHAZADA')

    def test_no_se_puede_resolver_dos_veces(self):
        s = crear_solicitud()
        self.resolver(s, accion='aprobar_informal')
        self.resolver(s, accion='rechazar', motivo='Intento de rechazar algo ya aprobado.')
        s.refresh_from_db()
        self.assertEqual(s.estado, 'APROBADA')


class AccesoPanelTests(TestCase):

    def test_visitante_es_enviado_al_login(self):
        respuesta = self.client.get(reverse('panel:solicitudes'))
        self.assertEqual(respuesta.status_code, 302)
        self.assertIn(reverse('cuentas:login'), respuesta['Location'])

    def test_viajero_recibe_403(self):
        viajero = Usuario.objects.create_user('v@correo.cl', 'Viajero', 'Antuco2026')
        self.client.force_login(viajero)
        self.assertEqual(self.client.get(reverse('panel:solicitudes')).status_code, 403)

    def test_viajero_no_puede_aprobar(self):
        s = crear_solicitud()
        viajero = Usuario.objects.create_user('v@correo.cl', 'Viajero', 'Antuco2026')
        self.client.force_login(viajero)
        self.client.post(reverse('panel:solicitud_resolver', args=[s.pk]), {'accion': 'aprobar_informal'})
        s.refresh_from_db()
        self.assertEqual(s.estado, 'PENDIENTE')
