"""Notificaciones dentro de la plataforma (sección 8.3).

Formato compartido con el panel del administrador del otro equipo (sección 14.2).
"""
import logging

from django.db import transaction

logger = logging.getLogger(__name__)

TIPOS = {
    "nueva_solicitud", "solicitud_aceptada", "solicitud_rechazada", "reserva_cancelada",
    "reembolso_pendiente", "evaluacion_por_moderar", "evaluacion_publicada",
    "evaluacion_rechazada", "respuesta_publicada", "revision_solicitada",
    "permanencia_bajo_minimo", "suscripcion_en_gracia", "suscripcion_suspendida",
    "cambio_propuesto", "cambio_aprobado", "cambio_rechazado", "evaluar_experiencia",
}


def notificar(tipo, titulo, mensaje, destinatario_id=None, destinatario_rol=None,
              enlace="", datos=None):
    """Crea una notificación para un usuario o para todos los de un rol ("ADMIN")."""
    from .models import Notificacion

    if tipo not in TIPOS:
        raise ValueError(f"Tipo de notificación desconocido: {tipo}")
    if destinatario_id is None and not destinatario_rol:
        raise ValueError("Se necesita destinatario_id o destinatario_rol.")
    try:
        with transaction.atomic():  # savepoint: si falla, no rompe la transacción externa
            return Notificacion.objects.create(
                destinatario_id=destinatario_id, destinatario_rol=destinatario_rol or "", tipo=tipo,
                titulo=titulo[:150], mensaje=mensaje, enlace=enlace, datos=dict(datos or {}))
    except Exception:  # noqa: BLE001 – un aviso nunca debe botar la acción principal
        logger.exception("No se pudo crear la notificación %s", tipo)
        return None
