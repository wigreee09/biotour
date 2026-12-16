"""Operaciones del EMPRENDEDOR sobre solicitudes y reservas (sección 7.15 D, E, F)."""
from django.db import IntegrityError, transaction
from django.utils import timezone

from apps.catalogo.models import Disponibilidad, Modalidad
from apps.comun.actividad import registrar
from apps.comun.excepciones import Conflicto
from apps.comun.notificaciones import notificar

from .models import Reserva
from .services import inicio_programado
from .solicitudes import dias_ocupados

MOTIVO_AUTO = "Las fechas solicitadas ya no están disponibles."


def _bloquear(reserva_id, emprendedor):
    """Bloquea modalidad y reserva (en ese orden) y verifica propiedad."""
    reserva = Reserva.objects.select_related("modalidad__emprendimiento").get(
        pk=reserva_id, modalidad__emprendimiento__emprendedor=emprendedor)
    Modalidad.objects.select_for_update().get(pk=reserva.modalidad_id)
    return Reserva.objects.select_for_update().select_related(
        "modalidad__emprendimiento", "viajero").get(pk=reserva.pk)


def aceptar(reserva_id, emprendedor):
    with transaction.atomic():
        r = _bloquear(reserva_id, emprendedor)
        emp = r.modalidad.emprendimiento
        if r.estado != "PENDIENTE":
            raise Conflicto("Esta solicitud ya fue respondida o cancelada.")
        if emp.estado != "PUBLICADO":
            raise Conflicto("Tu emprendimiento no está publicado: no puede aprobar solicitudes.")
        if r.fecha_inicio < timezone.localdate():
            raise Conflicto("La fecha de inicio ya pasó; rechaza esta solicitud.")
        dias = dias_ocupados(emp.tipo, r.fecha_inicio, r.fecha_fin)
        try:
            with transaction.atomic():
                Disponibilidad.objects.bulk_create([
                    Disponibilidad(modalidad_id=r.modalidad_id, fecha=d, estado="RESERVADA",
                                   reserva=r, origen="RESERVA") for d in dias])
        except IntegrityError:
            raise Conflicto("Alguno de esos días ya está bloqueado o reservado.")
        ahora = timezone.now()
        r.estado, r.respondida_en = "ACEPTADA", ahora
        r.save(update_fields=["estado", "respondida_en", "actualizada_en"])

        # Rechazo automático de las pendientes que se cruzan (decisión D-04, CP-03).
        cruzadas = list(Reserva.objects.select_for_update().filter(
            modalidad_id=r.modalidad_id, estado="PENDIENTE", fecha_inicio__lte=dias[-1],
            fecha_fin__gte=dias[0]).exclude(pk=r.pk))
        cruzadas = [c for c in cruzadas
                    if set(dias_ocupados(emp.tipo, c.fecha_inicio, c.fecha_fin)) & set(dias)]
        for c in cruzadas:
            c.estado, c.motivo_rechazo, c.respondida_en = "RECHAZADA", MOTIVO_AUTO, ahora
            c.save(update_fields=["estado", "motivo_rechazo", "respondida_en", "actualizada_en"])

        def avisar():
            registrar(emprendedor, "reserva.aceptada", "reserva", r.id, {"codigo": r.codigo})
            notificar("solicitud_aceptada", "¡Tu reserva fue aprobada!",
                      f"{r.codigo} · {emp.nombre}. Ya puedes ver la dirección y los datos para "
                      "la transferencia.", destinatario_id=r.viajero_id,
                      enlace=f"/mis-reservas/{r.id}")
            for c in cruzadas:
                notificar("solicitud_rechazada", "Solicitud no disponible",
                          f"{c.codigo}: {MOTIVO_AUTO}", destinatario_id=c.viajero_id,
                          enlace=f"/mis-reservas/{c.id}")
        transaction.on_commit(avisar)
    return r, len(cruzadas)


def rechazar(reserva_id, emprendedor, motivo):
    if not (motivo or "").strip():
        raise ValueError("motivo")
    with transaction.atomic():
        r = _bloquear(reserva_id, emprendedor)
        if r.estado != "PENDIENTE":
            raise Conflicto("Esta solicitud ya fue respondida o cancelada.")
        r.estado, r.motivo_rechazo, r.respondida_en = "RECHAZADA", motivo.strip(), timezone.now()
        r.save(update_fields=["estado", "motivo_rechazo", "respondida_en", "actualizada_en"])
        transaction.on_commit(lambda: (
            registrar(emprendedor, "reserva.rechazada", "reserva", r.id),
            notificar("solicitud_rechazada", "Tu solicitud fue rechazada",
                      f"{r.codigo}: {r.motivo_rechazo}", destinatario_id=r.viajero_id,
                      enlace=f"/mis-reservas/{r.id}")))
    return r


def cancelar_por_prestador(reserva_id, emprendedor, motivo):
    """Devolución del 100 % (T&C 12). Se avisa al viajero y a BioTour."""
    if not (motivo or "").strip():
        raise ValueError("motivo")
    with transaction.atomic():
        r = _bloquear(reserva_id, emprendedor)
        if r.estado != "ACEPTADA":
            raise Conflicto("Solo se pueden cancelar reservas aprobadas.")
        if timezone.now() >= inicio_programado(r.fecha_inicio, r.hora_inicio_servicio):
            raise Conflicto("La reserva ya comenzó; no se puede cancelar.")
        r.estado, r.cancelada_en = "CANCELADA_PRESTADOR", timezone.now()
        r.motivo_cancelacion, r.porcentaje_devolucion = motivo.strip(), 100
        r.estado_reembolso = "PENDIENTE" if r.pago_recibido else "NO_APLICA"
        r.save()
        Disponibilidad.objects.filter(reserva=r).delete()

        def avisar():
            registrar(emprendedor, "reserva.cancelada_prestador", "reserva", r.id)
            notificar("reserva_cancelada", "El emprendedor canceló tu reserva",
                      f"{r.codigo}: {r.motivo_cancelacion}. Te corresponde el 100 % de "
                      "devolución.", destinatario_id=r.viajero_id, enlace=f"/mis-reservas/{r.id}")
            notificar("reserva_cancelada", "Cancelación por parte de un prestador",
                      f"{r.modalidad.emprendimiento.nombre} canceló una reserva aprobada.",
                      destinatario_rol="ADMIN", enlace="/panel/emprendimientos/")
        transaction.on_commit(avisar)
    return r


def marcar_pago_recibido(reserva_id, emprendedor):
    with transaction.atomic():
        r = _bloquear(reserva_id, emprendedor)
        if r.estado != "ACEPTADA":
            raise Conflicto("Solo en reservas aprobadas.")
        r.pago_recibido, r.pago_recibido_en = True, timezone.now()
        r.save(update_fields=["pago_recibido", "pago_recibido_en", "actualizada_en"])
    registrar(emprendedor, "reserva.pago_recibido", "reserva", r.id)
    return r


def marcar_reembolso_realizado(reserva_id, emprendedor):
    with transaction.atomic():
        r = _bloquear(reserva_id, emprendedor)
        if r.estado_reembolso != "PENDIENTE":
            raise Conflicto("Esta reserva no tiene un reembolso pendiente.")
        r.estado_reembolso, r.reembolso_marcado_en = "REALIZADO", timezone.now()
        r.save(update_fields=["estado_reembolso", "reembolso_marcado_en", "actualizada_en"])
    registrar(emprendedor, "reembolso.realizado", "reserva", r.id)
    return r
