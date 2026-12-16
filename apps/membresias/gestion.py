"""
Gestión de emprendedores por BioTour (CC-13).

- Ocultar: el emprendimiento deja de aparecer en el portal, pero la cuenta y los datos se conservan.
- Cancelar suscripción: se da de baja el emprendimiento y su membresía.
- Reactivar: vuelve a publicarse y la suscripción retoma su estado según sus fechas.
Cada acción queda registrada (fecha, motivo y administrador) y se avisa por correo al emprendedor.
"""
from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.mail import send_mail
from django.db import transaction
from django.template.loader import render_to_string
from django.utils import timezone

from apps.emprendimientos.models import EstadoEmprendimiento

from .models import EstadoSuscripcion

MOTIVOS = [
    ('Pago pendiente', 'Pago de membresía pendiente'),
    ('Solicitud del emprendedor', 'Lo solicitó el emprendedor'),
    ('Incumplimiento de calidad', 'Incumplimiento del compromiso de calidad'),
    ('Información incorrecta', 'Información incorrecta en la ficha'),
    ('Otro', 'Otro motivo'),
]


def _correo(emprendimiento, asunto, plantilla, motivo=None):
    texto = render_to_string(plantilla, {'e': emprendimiento, 'motivo': motivo})
    destino = emprendimiento.emprendedor.email
    transaction.on_commit(lambda: send_mail(asunto, texto, settings.DEFAULT_FROM_EMAIL, [destino]))


def _validar_motivo(motivo):
    if motivo not in dict(MOTIVOS):
        raise ValidationError('Elige un motivo de la lista.')


@transaction.atomic
def ocultar(emprendimiento, admin, motivo):
    _validar_motivo(motivo)
    if emprendimiento.estado != EstadoEmprendimiento.PUBLICADO:
        raise ValidationError('Solo se puede ocultar un emprendimiento publicado.')
    emprendimiento.estado = EstadoEmprendimiento.OCULTO
    emprendimiento.save(update_fields=['estado'])
    s = emprendimiento.suscripcion
    s.estado, s.motivo_baja, s.admin_baja = EstadoSuscripcion.OCULTA, motivo, admin
    s.save(update_fields=['estado', 'motivo_baja', 'admin_baja'])
    _correo(emprendimiento, 'Tu emprendimiento quedó oculto en BioTour', 'correos/emprendimiento_oculto.txt', motivo)


@transaction.atomic
def cancelar_suscripcion(emprendimiento, admin, motivo):
    _validar_motivo(motivo)
    if emprendimiento.estado == EstadoEmprendimiento.DADO_DE_BAJA:
        raise ValidationError('Este emprendimiento ya está dado de baja.')
    emprendimiento.estado = EstadoEmprendimiento.DADO_DE_BAJA
    emprendimiento.save(update_fields=['estado'])
    s = emprendimiento.suscripcion
    s.estado, s.motivo_baja, s.admin_baja = EstadoSuscripcion.CANCELADA, motivo, admin
    s.fecha_baja = timezone.localdate()
    s.save(update_fields=['estado', 'motivo_baja', 'admin_baja', 'fecha_baja'])
    _correo(emprendimiento, 'Se canceló tu suscripción a BioTour', 'correos/emprendimiento_cancelado.txt', motivo)


def _estado_segun_fechas(s):
    hoy = timezone.localdate()
    if s.proximo_vencimiento and s.proximo_vencimiento >= hoy:
        return EstadoSuscripcion.ACTIVA
    if not s.fecha_activacion and s.fecha_fin_prueba >= hoy:
        return EstadoSuscripcion.EN_PRUEBA
    return EstadoSuscripcion.VENCIDA


@transaction.atomic
def reactivar(emprendimiento, admin):
    if emprendimiento.estado == EstadoEmprendimiento.PUBLICADO:
        raise ValidationError('Este emprendimiento ya está publicado.')
    emprendimiento.estado = EstadoEmprendimiento.PUBLICADO
    emprendimiento.save(update_fields=['estado'])
    s = emprendimiento.suscripcion
    s.estado = _estado_segun_fechas(s)
    s.motivo_baja = s.fecha_baja = None
    s.admin_baja = admin
    s.save(update_fields=['estado', 'motivo_baja', 'fecha_baja', 'admin_baja'])
    _correo(emprendimiento, 'Tu emprendimiento vuelve a estar publicado en BioTour',
            'correos/emprendimiento_reactivado.txt')
