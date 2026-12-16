"""
Cambios que propone el prestador en su Espacio Emprendedor y que BioTour aprueba o rechaza aquí.

Al aprobar, el cambio se aplica solo. BioTour no ve los datos bancarios: solo sabe qué campos cambian.
"""
import os

from django.core.exceptions import ValidationError
from django.core.files.storage import default_storage
from django.db import transaction
from django.utils import timezone

from apps.afiliacion.models import Plan
from apps.calidad.models import EstadoResena
from apps.calidad.resenas import recalcular_calificacion
from apps.calificaciones.models import Evaluacion
from apps.calificaciones.services import aplicar_moderacion
from apps.catalogo.models import Actividad
from apps.catalogos.models import Comuna
from apps.comun.actividad import registrar
from apps.comun.cifrado import descifrar
from apps.comun.notificaciones import notificar
from apps.emprendedor.models import SolicitudCambio
from apps.emprendimientos.models import MediaEmprendimiento, Subtipo, TipoMedio, tipo_servicio
from apps.usuarios.models import PerfilEmprendedor

Tipo, Estado = SolicitudCambio.Tipo, SolicitudCambio.Estado
ETIQUETAS = {
    'nombre': 'Nombre', 'descripcion': 'Descripción', 'categoria': 'Categoría', 'comuna': 'Comuna',
    'sector': 'Sector', 'direccion_exacta': 'Dirección exacta', 'latitud': 'Latitud', 'longitud': 'Longitud',
    'indicaciones_acceso': 'Cómo llegar', 'accesible': 'Accesible',
    'accesibilidad_detalle': 'Detalle de accesibilidad', 'actividades': 'Actividades', 'plan': 'Plan',
    'banco': 'Banco', 'tipo_cuenta': 'Tipo de cuenta', 'numero_cuenta': 'Número de cuenta', 'titular': 'Titular',
    'rut_titular': 'RUT del titular',
}


def _texto(campo, valor):
    if valor in (None, '', []):
        return '—'
    if campo == 'comuna':
        return Comuna.objects.filter(codigo=valor).values_list('nombre', flat=True).first() or valor
    if campo == 'categoria':
        return dict(Subtipo.choices).get(valor, valor)
    if campo == 'actividades':
        return ', '.join(Actividad.objects.filter(pk__in=valor).values_list('nombre', flat=True)) or '—'
    if campo == 'accesible':
        return 'Sí' if valor else 'No'
    return valor


def comparacion(s):
    """[(campo, valor actual, valor propuesto)] para la pantalla."""
    nuevos, actuales = s.datos_nuevos or {}, s.datos_actuales or {}
    if s.tipo == Tipo.DATOS_BANCARIOS:
        return [(ETIQUETAS.get(c, c), 'Reservado', 'Reservado') for c in nuevos]
    if s.tipo == Tipo.CAMBIO_PLAN:
        return [('Plan', actuales.get('plan') or '—', nuevos.get('plan') or '—')]
    if s.tipo == Tipo.INFORMACION_PUBLICA:
        return [(ETIQUETAS.get(c, c), _texto(c, actuales.get(c)), _texto(c, v)) for c, v in nuevos.items()]
    return []


def foto(s):
    """Dirección (firmada en la nube) de la foto propuesta o de la que se pide eliminar."""
    if s.tipo == Tipo.FOTOGRAFIA:
        return default_storage.url(s.datos_nuevos['archivo'])
    if s.tipo == Tipo.ELIMINAR_FOTOGRAFIA and s.emprendimiento:
        medio = s.emprendimiento.medios.filter(pk=s.datos_nuevos.get('foto_id')).first()
        return medio.url_publica if medio else None
    return None


# ------------------------------------------------------------------ Aplicar
def _informacion(s):
    emp, campos = s.emprendimiento, []
    for campo, valor in s.datos_nuevos.items():
        if campo == 'actividades':
            continue
        if campo == 'comuna':
            comuna = Comuna.objects.filter(codigo=valor).first()
            if comuna is None:
                raise ValidationError('La comuna propuesta no existe.')
            emp.comuna = comuna
            if not comuna.activa:  # así aparece también en los filtros del portal
                comuna.activa = True
                comuna.save(update_fields=['activa'])
        elif campo == 'categoria':
            if valor not in Subtipo.values:
                raise ValidationError('La categoría propuesta no existe.')
            tipo = tipo_servicio(Subtipo(valor))
            if tipo != emp.tipo and emp.modalidades.filter(reservas__isnull=False).exists():
                raise ValidationError('Ya tiene reservas: no puede pasar de alojamiento a experiencia ni al revés.')
            emp.subtipo, emp.tipo, campo = valor, tipo, 'subtipo'
            campos.append('tipo')
        elif campo in ('latitud', 'longitud'):
            setattr(emp, campo, valor or None)
        else:
            setattr(emp, campo, valor)
        campos.append(campo)
    emp.full_clean(exclude=[f.name for f in emp._meta.fields if f.name not in campos], validate_constraints=False)
    emp.save(update_fields=[*campos, 'actualizado_en'])
    if 'actividades' in s.datos_nuevos:
        emp.actividades.set(Actividad.objects.filter(pk__in=s.datos_nuevos['actividades'] or []))


def _datos_bancarios(s):
    perfil, _ = PerfilEmprendedor.objects.get_or_create(usuario=s.emprendedor, defaults={
        'razon_social': s.emprendedor.nombre, 'correo_contacto': s.emprendedor.email})
    for campo, cifrado in s.datos_nuevos.items():
        setattr(perfil, campo, descifrar(cifrado))  # el modelo lo vuelve a cifrar al guardar
    perfil.save()


def _fotografia(s):
    emp, clave = s.emprendimiento, s.datos_nuevos['archivo']
    ultima = emp.medios.order_by('-orden').first()
    medio = MediaEmprendimiento(
        emprendimiento=emp, modalidad=s.modalidad, tipo=TipoMedio.FOTO, orden=ultima.orden + 1 if ultima else 0,
        texto_alternativo=s.datos_nuevos.get('texto_alternativo', '')[:200],
        es_portada=not s.modalidad_id and not emp.medios.filter(modalidad__isnull=True).exists())
    try:
        with default_storage.open(clave) as archivo:
            medio.archivo.save(os.path.basename(clave), archivo, save=True)
    except OSError:
        raise ValidationError('No se encontró la imagen propuesta. Pide al prestador que la envíe otra vez.')
    transaction.on_commit(lambda: default_storage.delete(clave))


def _eliminar_fotografia(s):
    medio = s.emprendimiento.medios.filter(pk=s.datos_nuevos['foto_id']).first()
    if medio is None:
        return
    clave, era_portada = medio.archivo.name, medio.es_portada
    medio.delete()
    if era_portada:
        otra = s.emprendimiento.medios.filter(modalidad__isnull=True, tipo=TipoMedio.FOTO).order_by('orden').first()
        if otra:
            otra.es_portada = True
            otra.save(update_fields=['es_portada'])
    transaction.on_commit(lambda: default_storage.delete(clave))


def _plan(s, precio):
    suscripcion = getattr(s.emprendimiento, 'suscripcion', None)
    plan = Plan.objects.filter(pk=s.datos_nuevos.get('plan_id'), activo=True).first()
    if suscripcion is None or plan is None:
        raise ValidationError('Este emprendimiento no tiene una membresía o el plan ya no existe.')
    if plan.es_a_convenir and not precio:
        raise ValidationError('Indica el precio mensual acordado para este plan.')
    suscripcion.plan = plan
    suscripcion.precio_acordado = precio if plan.es_a_convenir else None
    suscripcion.save(update_fields=['plan', 'precio_acordado'])


# ------------------------------------------------------------------ Resolver
def _pendiente(pk):
    s = SolicitudCambio.objects.select_for_update().get(pk=pk)
    if s.estado != Estado.PENDIENTE:
        raise ValidationError('Esta propuesta ya fue revisada.')
    return s


def _cerrar(s, admin, estado, comentario):
    s.estado, s.comentario_admin, s.revisado_por, s.revisado_en = estado, comentario, admin, timezone.now()
    s.save(update_fields=['estado', 'comentario_admin', 'revisado_por', 'revisado_en'])
    aprobada = estado == Estado.APROBADA
    registrar(admin, 'cambio.aprobado' if aprobada else 'cambio.rechazado', 'solicitud_cambio', s.pk)
    notificar('cambio_aprobado' if aprobada else 'cambio_rechazado',
              'BioTour aprobó tu cambio' if aprobada else 'BioTour no aprobó tu cambio',
              f'{s.get_tipo_display()}. {comentario}'.strip(), destinatario_id=s.emprendedor_id,
              enlace='/emprendedor/plan' if s.tipo == Tipo.CAMBIO_PLAN else '/emprendedor/emprendimiento')


@transaction.atomic
def aprobar(pk, admin, precio=None):
    s = _pendiente(pk)
    if s.tipo == Tipo.CAMBIO_PLAN:
        _plan(s, precio)
    else:
        {Tipo.INFORMACION_PUBLICA: _informacion, Tipo.DATOS_BANCARIOS: _datos_bancarios,
         Tipo.FOTOGRAFIA: _fotografia, Tipo.ELIMINAR_FOTOGRAFIA: _eliminar_fotografia}[s.tipo](s)
    _cerrar(s, admin, Estado.APROBADA, '')


@transaction.atomic
def rechazar(pk, admin, motivo):
    motivo = (motivo or '').strip()[:1000]
    if len(motivo) < 5:
        raise ValidationError('Explica al prestador por qué no se aprueba.')
    s = _pendiente(pk)
    if s.tipo == Tipo.FOTOGRAFIA:
        clave = s.datos_nuevos['archivo']
        transaction.on_commit(lambda: default_storage.delete(clave))
    _cerrar(s, admin, Estado.RECHAZADA, motivo)


# ------------------------------------------------------------------ Respuestas y revisiones de reseñas
def respuestas_pendientes():
    return Evaluacion.objects.filter(respuesta_estado='PENDIENTE').select_related('emprendimiento')


def revisiones_pendientes():
    return (Evaluacion.objects.filter(revision_solicitada=True, revision_resuelta_en__isnull=True)
            .select_related('emprendimiento', 'resena'))


@transaction.atomic
def moderar_respuesta(evaluacion, admin, publicar):
    if evaluacion.respuesta_estado != 'PENDIENTE':
        raise ValidationError('Esta respuesta ya fue revisada.')
    evaluacion.respuesta_estado = 'PUBLICADA' if publicar else 'RECHAZADA'
    evaluacion.save(update_fields=['respuesta_estado'])
    registrar(admin, 'evaluacion.respuesta_moderada', 'evaluacion', evaluacion.pk, {'publicada': publicar})
    notificar('respuesta_publicada', 'Tu respuesta fue publicada' if publicar else 'Tu respuesta no fue publicada',
              evaluacion.emprendimiento.nombre, destinatario_id=evaluacion.emprendimiento.emprendedor_id,
              enlace='/emprendedor/evaluaciones')


@transaction.atomic
def resolver_revision(evaluacion, admin, mantener, motivo=''):
    """El prestador pidió revisar una reseña publicada: BioTour la mantiene o la retira."""
    if not evaluacion.revision_solicitada or evaluacion.revision_resuelta_en:
        raise ValidationError('Esta reseña no tiene una revisión pendiente.')
    if not mantener and len((motivo or '').strip()) < 5:
        raise ValidationError('Indica por qué se retira la reseña.')
    evaluacion.revision_resuelta_en = timezone.now()
    evaluacion.save(update_fields=['revision_resuelta_en'])
    if not mantener and evaluacion.resena:
        resena = evaluacion.resena
        resena.estado, resena.motivo_rechazo = EstadoResena.RECHAZADA, motivo.strip()[:200]
        resena.admin_moderador, resena.fecha_moderacion = admin, timezone.now()
        resena.save(update_fields=['estado', 'motivo_rechazo', 'admin_moderador', 'fecha_moderacion'])
        recalcular_calificacion(resena.emprendimiento)
        aplicar_moderacion(resena)
    registrar(admin, 'evaluacion.revision_resuelta', 'evaluacion', evaluacion.pk, {'se_mantiene': mantener})
    notificar('revision_solicitada', 'BioTour revisó la reseña',
              f"{evaluacion.emprendimiento.nombre}: la reseña "
              f"{'se mantiene publicada' if mantener else 'fue retirada'}.",
              destinatario_id=evaluacion.emprendimiento.emprendedor_id, enlace='/emprendedor/evaluaciones')
