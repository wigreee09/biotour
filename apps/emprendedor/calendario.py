"""Calendario por modalidad del emprendedor (sección 7.15 H)."""
import calendar
from datetime import date, timedelta

from django.db import IntegrityError, transaction
from django.utils import timezone

from apps.catalogo.models import Disponibilidad
from apps.comun.actividad import registrar
from apps.comun.excepciones import Conflicto
from apps.reservas.models import Reserva
from apps.reservas.solicitudes import dias_ocupados


def mes(modalidad, anio, numero):
    primero = date(anio, numero, 1)
    ultimo = date(anio, numero, calendar.monthrange(anio, numero)[1])
    filas = {d.fecha: d for d in Disponibilidad.objects.filter(
        modalidad=modalidad, fecha__range=(primero, ultimo)).select_related("reserva__viajero")}
    pendientes = {}
    tipo = modalidad.emprendimiento.tipo
    for r in Reserva.objects.filter(modalidad=modalidad, estado="PENDIENTE",
                                    fecha_inicio__lte=ultimo, fecha_fin__gte=primero):
        for d in dias_ocupados(tipo, r.fecha_inicio, r.fecha_fin):
            pendientes[d] = pendientes.get(d, 0) + 1
    hoy = timezone.localdate()
    dias = []
    for i in range((ultimo - primero).days + 1):
        d = primero + timedelta(days=i)
        fila = filas.get(d)
        dias.append({
            "fecha": d,
            "estado": fila.estado if fila else "LIBRE",
            "origen": fila.origen if fila else None,
            "reserva": ({"id": fila.reserva_id, "codigo": fila.reserva.codigo,
                         "viajero": fila.reserva.viajero.nombre}
                        if fila and fila.reserva_id else None),
            "pendientes": pendientes.get(d, 0),
            "pasado": d < hoy,
        })
    return {"modalidad_id": modalidad.id, "mes": f"{anio:04d}-{numero:02d}", "dias": dias}


def _validar_fechas(fechas):
    hoy = timezone.localdate()
    if not fechas:
        raise ValueError("Selecciona al menos un día.")
    if any(f < hoy for f in fechas):
        raise ValueError("No se pueden modificar días pasados.")
    if len(fechas) > 366:
        raise ValueError("Demasiados días seleccionados.")


def bloquear(modalidad, fechas, usuario):
    _validar_fechas(fechas)
    with transaction.atomic():
        existentes = {d.fecha: d for d in Disponibilidad.objects.select_for_update().filter(
            modalidad=modalidad, fecha__in=fechas)}
        if any(d.estado == "RESERVADA" for d in existentes.values()):
            raise Conflicto("No puedes bloquear un día con una reserva aprobada (CP-08).")
        nuevas = [f for f in set(fechas) if f not in existentes]
        try:
            Disponibilidad.objects.bulk_create([
                Disponibilidad(modalidad=modalidad, fecha=f, estado="BLOQUEADA", origen="MANUAL")
                for f in nuevas])
        except IntegrityError:
            raise Conflicto("Otro cambio modificó estos días. Recarga el calendario.")
    tipo = modalidad.emprendimiento.tipo
    afectadas = [r.codigo for r in Reserva.objects.filter(modalidad=modalidad, estado="PENDIENTE")
                 if set(dias_ocupados(tipo, r.fecha_inicio, r.fecha_fin)) & set(fechas)]
    registrar(usuario, "calendario.bloqueo", "modalidad", modalidad.id, {"dias": len(nuevas)})
    return {"bloqueados": len(nuevas), "solicitudes_afectadas": afectadas}


def habilitar(modalidad, fechas, usuario):
    _validar_fechas(fechas)
    borradas, _ = Disponibilidad.objects.filter(modalidad=modalidad, fecha__in=fechas,
                                                estado="BLOQUEADA", origen="MANUAL").delete()
    registrar(usuario, "calendario.habilitacion", "modalidad", modalidad.id, {"dias": borradas})
    return {"habilitados": borradas}
