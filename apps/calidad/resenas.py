"""
Reseñas por revisar (CC-14).

Las reseñas las escriben los viajeros en el módulo de Reservas, después de su estadía.
Reservas las envía a este portal por la API y quedan PENDIENTES: BioTour las revisa y decide
si se publican o se rechazan (por ejemplo, por lenguaje ofensivo o datos personales).
Solo las reseñas publicadas cuentan para la calificación pública del emprendimiento.
"""
from decimal import ROUND_HALF_UP, Decimal

from django.core.exceptions import ValidationError
from django.db import transaction
from django.db.models import Avg, Count
from django.utils import timezone

from apps.calificaciones.services import aplicar_moderacion, estado_permanencia
from apps.emprendimientos.models import Emprendimiento

from .alertas import revisar_calificacion
from .models import EstadoResena, Resena


def recibir_resena(id_emprendimiento, id_reserva_externa, nombre_viajero, calificacion, comentario=''):
    """Registra una reseña enviada por el módulo de Reservas. Si la reserva ya envió una, la devuelve."""
    try:
        calificacion = int(calificacion)
    except (TypeError, ValueError):
        raise ValidationError('La calificación debe ser un número del 1 al 5.')
    if not 1 <= calificacion <= 5:
        raise ValidationError('La calificación debe ser un número del 1 al 5.')
    emprendimiento = Emprendimiento.objects.filter(pk=id_emprendimiento).first()
    if emprendimiento is None or not emprendimiento.es_formal:
        raise ValidationError('El emprendimiento no existe o no recibe reservas.')
    if not id_reserva_externa or not nombre_viajero:
        raise ValidationError('Faltan la reserva o el nombre del viajero.')
    resena, _ = Resena.objects.get_or_create(
        id_reserva_externa=str(id_reserva_externa)[:40],
        defaults={'emprendimiento': emprendimiento, 'nombre_viajero': str(nombre_viajero)[:60],
                  'calificacion': calificacion, 'comentario': (comentario or '')[:2000]})
    return resena


def recalcular_calificacion(emprendimiento):
    datos = emprendimiento.resenas.filter(estado=EstadoResena.PUBLICADA).aggregate(
        promedio=Avg('calificacion'), total=Count('id_resena'))
    promedio = datos['promedio']
    emprendimiento.calificacion_promedio = (Decimal(promedio).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
                                            if promedio is not None else None)
    emprendimiento.total_resenas = datos['total']
    emprendimiento.estado_permanencia = estado_permanencia(promedio, datos['total'])
    emprendimiento.save(update_fields=['calificacion_promedio', 'total_resenas', 'estado_permanencia'])
    revisar_calificacion(emprendimiento)


def _moderar(resena, admin):
    if resena.estado != EstadoResena.PENDIENTE:
        raise ValidationError('Esta reseña ya fue revisada.')
    resena.admin_moderador = admin
    resena.fecha_moderacion = timezone.now()


@transaction.atomic
def publicar(resena, admin):
    _moderar(resena, admin)
    resena.estado = EstadoResena.PUBLICADA
    resena.save(update_fields=['estado', 'admin_moderador', 'fecha_moderacion'])
    recalcular_calificacion(resena.emprendimiento)
    aplicar_moderacion(resena)


@transaction.atomic
def rechazar(resena, admin, motivo):
    if not motivo or len(motivo.strip()) < 5:
        raise ValidationError('Indica el motivo del rechazo.')
    _moderar(resena, admin)
    resena.estado = EstadoResena.RECHAZADA
    resena.motivo_rechazo = motivo.strip()[:200]
    resena.save(update_fields=['estado', 'motivo_rechazo', 'admin_moderador', 'fecha_moderacion'])
    aplicar_moderacion(resena)
