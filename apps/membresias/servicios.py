"""Reglas de negocio de las membresías: prueba gratis, cobro mensual y vencimientos."""
import calendar
from datetime import date, timedelta

from django.core.exceptions import ValidationError
from django.db import transaction
from django.utils import timezone

from .models import EstadoPago, EstadoSuscripcion, PagoMembresia, Suscripcion, TipoPago
from .pasarela import obtener_pasarela

ESTADOS_PAGABLES = (EstadoSuscripcion.EN_PRUEBA, EstadoSuscripcion.ACTIVA, EstadoSuscripcion.VENCIDA)


def iniciar_prueba_gratis(emprendimiento, plan, precio_acordado=None):
    """Crea la suscripción en prueba gratis al aprobar una afiliación (los días los define el plan)."""
    hoy = timezone.localdate()
    return Suscripcion.objects.create(
        emprendimiento=emprendimiento,
        plan=plan,
        precio_acordado=precio_acordado,
        estado=EstadoSuscripcion.EN_PRUEBA,
        fecha_inicio_prueba=hoy,
        fecha_fin_prueba=hoy + timedelta(days=plan.dias_prueba),
    )


def sumar_un_mes(fecha):
    mes = fecha.month % 12 + 1
    anio = fecha.year + (fecha.month == 12)
    return date(anio, mes, min(fecha.day, calendar.monthrange(anio, mes)[1]))


@transaction.atomic
def iniciar_pago(suscripcion):
    """Crea el pago PENDIENTE y pide a la pasarela la dirección para pagar."""
    if suscripcion.estado not in ESTADOS_PAGABLES:
        raise ValidationError('Esta membresía no se puede pagar en su estado actual.')
    monto = suscripcion.monto_mensual
    if not monto:
        raise ValidationError('El precio de tu plan aún no está acordado con BioTour.')
    hoy = timezone.localdate()
    pago = PagoMembresia.objects.create(
        suscripcion=suscripcion, plan=suscripcion.plan, monto=monto, periodo=hoy.replace(day=1),
        tipo=TipoPago.RENOVACION if suscripcion.fecha_activacion else TipoPago.NUEVA)
    pasarela = obtener_pasarela()
    id_transaccion, url = pasarela.crear_cobro(pago)
    pago.id_transaccion_pasarela, pago.pasarela = id_transaccion, pasarela.nombre
    pago.save(update_fields=['id_transaccion_pasarela', 'pasarela'])
    return pago, url


@transaction.atomic
def confirmar_pago(pago, aprobado):
    """Registra el resultado del pago. Si se aprueba, la membresía queda ACTIVA por un mes más."""
    pago = PagoMembresia.objects.select_for_update().select_related('suscripcion').get(pk=pago.pk)
    if pago.estado != EstadoPago.PENDIENTE:
        return pago  # Ya se procesó (por ejemplo, llegó dos veces el aviso de la pasarela).
    pago.estado = EstadoPago.APROBADO if aprobado else EstadoPago.RECHAZADO
    pago.fecha_pago = timezone.now()
    pago.save(update_fields=['estado', 'fecha_pago'])
    if aprobado:
        s = pago.suscripcion
        hoy = timezone.localdate()
        base = s.proximo_vencimiento if s.proximo_vencimiento and s.proximo_vencimiento >= hoy else hoy
        if s.estado == EstadoSuscripcion.EN_PRUEBA and s.fecha_fin_prueba > base:
            base = s.fecha_fin_prueba  # Pagar durante la prueba no le quita días gratis.
        s.estado = EstadoSuscripcion.ACTIVA
        s.fecha_activacion = s.fecha_activacion or hoy
        s.proximo_vencimiento = sumar_un_mes(base)
        s.save(update_fields=['estado', 'fecha_activacion', 'proximo_vencimiento'])
    return pago


def actualizar_vencimientos(hoy=None):
    """Marca como VENCIDAS las pruebas terminadas y las membresías sin pagar. Devuelve cuántas cambiaron."""
    hoy = hoy or timezone.localdate()
    vencidas = Suscripcion.objects.filter(estado=EstadoSuscripcion.EN_PRUEBA, fecha_fin_prueba__lt=hoy)
    vencidas = vencidas | Suscripcion.objects.filter(estado=EstadoSuscripcion.ACTIVA, proximo_vencimiento__lt=hoy)
    return vencidas.update(estado=EstadoSuscripcion.VENCIDA)
