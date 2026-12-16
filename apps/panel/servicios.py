"""
Revisión de solicitudes de afiliación por BioTour.

Al aprobar, BioTour decide la modalidad:
- FORMAL: solo si el emprendedor declaró inicio de actividades y BioTour lo verificó en el SII.
- INFORMAL: perfil general con WhatsApp, sin reservas ni pago en línea (Ley 21.713).
"""
from datetime import timedelta

from django.conf import settings
from django.contrib.auth.tokens import default_token_generator
from django.core.exceptions import ValidationError
from django.core.mail import send_mail
from django.db import transaction
from django.template.loader import render_to_string
from django.urls import reverse
from django.utils import timezone
from django.utils.encoding import force_bytes
from django.utils.http import urlsafe_base64_encode

from apps.afiliacion.models import EnlaceCorreccion, EstadoSolicitud, Modalidad, SituacionTributaria
from apps.catalogos.models import PoliticaCancelacion
from apps.cuentas.models import Rol, Usuario
from apps.cuentas.validadores import normalizar_rut
from apps.emprendimientos.models import (SUBTIPO_POR_CATEGORIA, Emprendimiento, EmprendimientoFormal,
                                         EmprendimientoInformal, Subtipo, tipo_servicio)
from apps.membresias.servicios import iniciar_prueba_gratis
from apps.usuarios.models import PerfilEmprendedor

ESTADOS_REVISABLES = (EstadoSolicitud.PENDIENTE, EstadoSolicitud.REENVIADA)
MESES_PARA_FORMALIZARSE = 6

# Campos que BioTour puede pedir corregir (nombre interno: etiqueta visible)
CAMPOS_OBSERVABLES = {
    'nombre_emprendimiento': 'Nombre del emprendimiento',
    'descripcion_propuesta': 'Descripción',
    'direccion_exacta': 'Dirección',
    'telefono_privado': 'Teléfono',
    'whatsapp': 'WhatsApp',
    'rut_solicitante': 'RUT',
    'registro_sernatur': 'Registro Sernatur',
    'categoria': 'Categoría',
    'comuna': 'Comuna',
}


def _verificar_revisable(solicitud):
    if solicitud.estado not in ESTADOS_REVISABLES:
        raise ValidationError('Esta solicitud ya fue resuelta.')


def _correo(asunto, plantilla, destinatario, contexto):
    texto = render_to_string(plantilla, contexto)
    transaction.on_commit(lambda: send_mail(asunto, texto, settings.DEFAULT_FROM_EMAIL, [destinatario]))


def _cuenta_emprendedor(solicitud):
    usuario = Usuario.objects.filter(email=solicitud.email_contacto.lower()).first()
    if usuario is None:
        usuario = Usuario.objects.create_user(
            email=solicitud.email_contacto, nombre=solicitud.nombre_responsable, password=None,
            rol=Rol.EMPRENDEDOR, acepta_terminos=True, fecha_aceptacion_terminos=solicitud.fecha_postulacion)
    elif usuario.rol == Rol.VIAJERO:
        usuario.rol = Rol.EMPRENDEDOR
        usuario.save(update_fields=['rol'])
    return usuario


def _enlace_crear_clave(usuario):
    uid = urlsafe_base64_encode(force_bytes(usuario.pk))
    token = default_token_generator.make_token(usuario)
    return settings.SITIO_URL + reverse('cuentas:crear_clave', args=[uid, token])


@transaction.atomic
def aprobar_solicitud(solicitud, admin, modalidad, inicio_verificado=False):
    _verificar_revisable(solicitud)
    if modalidad not in Modalidad.values:
        raise ValidationError('Modalidad no válida.')
    if modalidad == Modalidad.FORMAL:
        if solicitud.situacion_tributaria != SituacionTributaria.CON_INICIO:
            raise ValidationError('Solo se aprueba como FORMAL a quien declaró inicio de actividades.')
        if not inicio_verificado:
            raise ValidationError('Antes de aprobar como FORMAL, verifica el inicio de actividades en el SII.')

    ahora = timezone.now()
    usuario = _cuenta_emprendedor(solicitud)
    subtipo = SUBTIPO_POR_CATEGORIA.get(solicitud.categoria.nombre, Subtipo.OTRA_EXPERIENCIA)
    emprendimiento = Emprendimiento.objects.create(
        solicitud=solicitud, emprendedor=usuario, comuna=solicitud.comuna, categoria=solicitud.categoria,
        nombre=solicitud.nombre_emprendimiento, descripcion=solicitud.descripcion_propuesta or '',
        tipo_formalizacion=modalidad, fecha_publicacion=ahora,
        tipo=tipo_servicio(subtipo), subtipo=subtipo, direccion_exacta=solicitud.direccion_exacta)

    if modalidad == Modalidad.FORMAL:
        EmprendimientoFormal.objects.create(
            emprendimiento=emprendimiento, tipo_persona=solicitud.tipo_persona,
            rut=normalizar_rut(solicitud.rut_solicitante), inicio_actividades_verificado=True,
            fecha_verificacion=ahora, admin_verificador=admin, registro_sernatur=solicitud.registro_sernatur,
            politica=PoliticaCancelacion.objects.filter(nombre='Moderada').first())
    else:
        EmprendimientoInformal.objects.create(
            emprendimiento=emprendimiento, whatsapp=solicitud.whatsapp or solicitud.telefono_privado,
            fecha_limite_formalizacion=timezone.localdate() + timedelta(days=30 * MESES_PARA_FORMALIZARSE))

    suscripcion = iniciar_prueba_gratis(emprendimiento, solicitud.plan)
    # Contacto que verá el viajero con su reserva aceptada (el prestador completa el resto en su espacio).
    PerfilEmprendedor.objects.get_or_create(usuario=usuario, defaults={
        'razon_social': solicitud.nombre_responsable, 'rut': normalizar_rut(solicitud.rut_solicitante),
        'registro_sernatur': solicitud.registro_sernatur or '',
        'telefono_contacto': solicitud.telefono_privado, 'correo_contacto': usuario.email})

    solicitud.estado = EstadoSolicitud.APROBADA
    solicitud.modalidad_aprobada = modalidad
    solicitud.admin_revisor = admin
    solicitud.fecha_resolucion = ahora
    solicitud.save(update_fields=['estado', 'modalidad_aprobada', 'admin_revisor', 'fecha_resolucion'])

    contexto = {'solicitud': solicitud, 'emprendimiento': emprendimiento, 'suscripcion': suscripcion,
                'formal': modalidad == Modalidad.FORMAL,
                'enlace_clave': _enlace_crear_clave(usuario) if not usuario.has_usable_password() else None,
                'meses': MESES_PARA_FORMALIZARSE}
    _correo('Tu afiliación a BioTour fue aprobada', 'correos/solicitud_aprobada.txt',
            solicitud.email_contacto, contexto)
    return emprendimiento


@transaction.atomic
def observar_solicitud(solicitud, admin, campos, motivo):
    _verificar_revisable(solicitud)
    campos = [c for c in campos if c in CAMPOS_OBSERVABLES]
    if not campos:
        raise ValidationError('Indica al menos un campo que se debe corregir.')
    if not motivo or len(motivo.strip()) < 10:
        raise ValidationError('Explica el motivo de la observación (mínimo 10 caracteres).')

    solicitud.enlaces.filter(usado=False, desactivado=False).update(desactivado=True)
    enlace = EnlaceCorreccion.objects.create(solicitud=solicitud)

    solicitud.estado = EstadoSolicitud.OBSERVADA
    solicitud.campos_observados = campos
    solicitud.motivo_resolucion = motivo.strip()
    solicitud.admin_revisor = admin
    solicitud.save(update_fields=['estado', 'campos_observados', 'motivo_resolucion', 'admin_revisor'])

    contexto = {'solicitud': solicitud, 'campos': [CAMPOS_OBSERVABLES[c] for c in campos],
                'enlace': settings.SITIO_URL + f'/afiliate/corregir/{enlace.token}/'}
    _correo('Tu solicitud a BioTour necesita correcciones', 'correos/solicitud_observada.txt',
            solicitud.email_contacto, contexto)
    return enlace


@transaction.atomic
def rechazar_solicitud(solicitud, admin, motivo):
    _verificar_revisable(solicitud)
    if not motivo or len(motivo.strip()) < 10:
        raise ValidationError('El rechazo debe indicar el motivo (mínimo 10 caracteres).')
    solicitud.estado = EstadoSolicitud.RECHAZADA
    solicitud.motivo_resolucion = motivo.strip()
    solicitud.admin_revisor = admin
    solicitud.fecha_resolucion = timezone.now()
    solicitud.save(update_fields=['estado', 'motivo_resolucion', 'admin_revisor', 'fecha_resolucion'])
    solicitud.enlaces.filter(usado=False, desactivado=False).update(desactivado=True)
    _correo('Respuesta a tu solicitud de afiliación a BioTour', 'correos/solicitud_rechazada.txt',
            solicitud.email_contacto, {'solicitud': solicitud})
