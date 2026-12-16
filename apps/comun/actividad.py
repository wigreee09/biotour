"""Registro de actividad (sección 8.2). Solo agrega filas.

Si el registro falla, la acción principal NO falla: se escribe el error en el log.
Nunca se guardan datos personales ni bancarios en "detalle".
"""
import logging

from django.db import transaction

logger = logging.getLogger(__name__)


def registrar(usuario, accion, entidad="", entidad_id=None, detalle=None, ip=None):
    from .models import RegistroActividad

    try:
        with transaction.atomic():  # savepoint: si falla, no rompe la transacción externa
            RegistroActividad.objects.create(
                usuario=usuario if getattr(usuario, "pk", None) else None,
                rol=getattr(usuario, "rol", "") or "", accion=str(accion), entidad=str(entidad),
                entidad_id=int(entidad_id) if entidad_id is not None else None,
                detalle=dict(detalle or {}), ip=ip)
    except Exception:  # noqa: BLE001
        logger.exception("No se pudo registrar la actividad %s", accion)
