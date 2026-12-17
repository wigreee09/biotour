"""
Revisión de solicitudes de afiliación por BioTour.

Al aprobar, BioTour decide la modalidad:
- FORMAL: solo si el emprendedor declaró inicio de actividades y BioTour lo verificó en el SII.
- INFORMAL: perfil general con WhatsApp, sin reservas ni pago en línea (Ley 21.713).
"""
from datetime import timedelta

from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import transaction
from django.template.loader import render_to_string
from django.utils import timezone

from apps.afiliacion.models import EnlaceCorreccion, EstadoSolicitud, Modalidad, SituacionTributaria
from apps.catalogos.models import PoliticaCancelacion
from apps.comun.correo import enviar, enviar_al_confirmar
from apps.cuentas.claves import enlace_clave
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


def _enlace_correccion(solicitud):
    """Enlace de corrección vigente de la solicitud, o None si ya se usó."""
    enlace = solicitud.enlaces.filter(usado=False, desactivado=False).order_by('-pk').first()
    return settings.SITIO_URL + f'/afiliate/corregir/{enlace.token}/' if enlace else None


def tiene_enlace_de_correccion(solicitud):
    return solicitud.estado == EstadoSolicitud.OBSERVADA and _enlace_correccion(solicitud) is not None


def puede_reenviar(solicitud):
    """Hay un correo con la respuesta de BioTour que se puede enviar otra vez."""
    if solicitud.estado == EstadoSolicitud.APROBADA:
        return hasattr(solicitud, 'emprendimiento')
    return solicitud.estado == EstadoSolicitud.RECHAZADA or tiene_enlace_de_correccion(solicitud)


def enlace_pendiente(solicitud):
    """Lo que el emprendedor necesita abrir para seguir: crear su contraseña o corregir. None si no falta nada."""
    if solicitud.estado == EstadoSolicitud.APROBADA and hasattr(solicitud, 'emprendimiento'):
        usuario = solicitud.emprendimiento.emprendedor
        return None if usuario.has_usable_password() else enlace_clave(usuario)
    return _enlace_correccion(solicitud) if solicitud.estado == EstadoSolicitud.OBSERVADA else None


def _correo_resolucion(solicitud):
    """Asunto y texto del correo que avisa la respuesta de BioTour, según el estado de la solicitud."""
    contexto = {'solicitud': solicitud}
    if solicitud.estado == EstadoSolicitud.APROBADA:
        asunto, plantilla = 'Tu afiliación a BioTour fue aprobada', 'correos/solicitud_aprobada.txt'
        emprendimiento = solicitud.emprendimiento
        contexto.update(emprendimiento=emprendimiento, suscripcion=emprendimiento.suscripcion,
                        formal=solicitud.modalidad_aprobada == Modalidad.FORMAL,
                        enlace_clave=enlace_pendiente(solicitud), meses=MESES_PARA_FORMALIZARSE,
                        enlace_reenvio=settings.SITIO_URL + '/cuenta/reenviar/')
    elif solicitud.estado == EstadoSolicitud.OBSERVADA:
        asunto, plantilla = 'Tu solicitud a BioTour necesita correcciones', 'correos/solicitud_observada.txt'
        contexto.update(campos=[CAMPOS_OBSERVABLES.get(c, c) for c in solicitud.campos_observados],
                        enlace=enlace_pendiente(solicitud))
    else:
        asunto, plantilla = 'Respuesta a tu solicitud de afiliación a BioTour', 'correos/solicitud_rechazada.txt'
    return asunto, render_to_string(plantilla, contexto)


def enviar_correo_resolucion(solicitud):
    """Envía otra vez la respuesta de BioTour. Devuelve True si el correo salió."""
    return enviar(*_correo_resolucion(solicitud), [solicitud.email_contacto])


def _avisar_resolucion(solicitud):
    """Envía la respuesta cuando la decisión queda guardada; solicitud.correo_enviado dice si salió."""
    enviar_al_confirmar(*_correo_resolucion(solicitud), [solicitud.email_contacto],
                        al_terminar=lambda salio: setattr(solicitud, 'correo_enviado', salio))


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

    iniciar_prueba_gratis(emprendimiento, solicitud.plan)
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

    _avisar_resolucion(solicitud)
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

    _avisar_resolucion(solicitud)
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
    _avisar_resolucion(solicitud)
