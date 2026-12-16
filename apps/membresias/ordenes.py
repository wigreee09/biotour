"""
Pago del plan con Mercado Pago de prueba: reglas del prototipo del docente sobre las tablas de BioTour.

- El pago (PagoMembresia) es la obligación y la orden (OrdenPago) es cada intento.
- Doble clic o reintento reutilizan el mismo pago, la misma orden y la misma clave de idempotencia.
- La membresía se activa únicamente cuando el servidor consulta la orden y Mercado Pago la informa acreditada;
  lo que diga el navegador o cerrar la ventana no acredita nada.
"""
from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import transaction
from django.urls import reverse
from django.utils import timezone

from . import mp, servicios
from .models import EstadoPago, OrdenPago, PagoMembresia, Suscripcion, TipoPago

PASARELA = 'MERCADO_PAGO_TEST'
DEVUELTA = ('refunded', 'charged_back', 'canceled', 'partially_refunded')


def activo():
    return settings.PASARELA_PAGO == PASARELA


@transaction.atomic
def preparar_pago(suscripcion):
    """Devuelve el pago pendiente de la mensualidad; lo crea solo si no existe uno igual."""
    s = Suscripcion.objects.select_for_update().select_related('plan').get(pk=suscripcion.pk)
    if s.estado not in servicios.ESTADOS_PAGABLES:
        raise ValidationError('Esta membresía no se puede pagar en su estado actual.')
    if not s.monto_mensual:
        raise ValidationError('El precio de tu plan aún no está acordado con BioTour.')
    if s.pagos.filter(en_revision=True).exists():
        raise ValidationError('Tienes un pago en revisión. BioTour te contactará para resolverlo.')
    pago = s.pagos.filter(estado=EstadoPago.PENDIENTE, pasarela=PASARELA, plan=s.plan,
                          monto=s.monto_mensual).order_by('pk').first()
    return pago or PagoMembresia.objects.create(
        suscripcion=s, plan=s.plan, monto=s.monto_mensual, periodo=timezone.localdate().replace(day=1),
        tipo=TipoPago.RENOVACION if s.fecha_activacion else TipoPago.NUEVA, pasarela=PASARELA)


def _retorno(pago):
    """Mercado Pago solo acepta direcciones públicas con HTTPS; en el PC se vuelve cerrando la ventana."""
    if not settings.SITIO_URL.startswith('https://'):
        return ''
    return settings.SITIO_URL.rstrip('/') + reverse('membresias:pago_mp', args=[pago.referencia])


def abrir_orden(pago):
    """Crea o reutiliza la orden y devuelve la dirección de Mercado Pago, o None si ya no corresponde pagar."""
    with transaction.atomic():
        pago = PagoMembresia.objects.select_for_update().get(pk=pago.pk)
        if pago.estado != EstadoPago.PENDIENTE:
            return None
        orden = pago.ordenes.last()
        if not orden or orden.cerrada:
            orden = OrdenPago.objects.create(pago=pago, payload=mp.armar_solicitud(
                pago.monto, pago.referencia, f'Membresía BioTour · {pago.plan.nombre}', _retorno(pago)))
    # La orden ya quedó guardada: si la conexión falla, el reintento usa la misma clave y la misma solicitud.
    if not orden.mp_id:
        datos = mp.crear(settings.MP_ACCESS_TOKEN, settings.MP_TEST_USER_ID, orden.payload, orden.clave)
        orden.mp_id, orden.checkout_url = datos['id'], datos['checkout_url']
        orden.estado = datos.get('status', 'created')
        orden.save(update_fields=['mp_id', 'checkout_url', 'estado', 'actualizada'])
        PagoMembresia.objects.filter(pk=pago.pk).update(id_transaccion_pasarela=orden.mp_id)
        return orden.checkout_url
    pago = conciliar(orden)
    if pago.estado != EstadoPago.PENDIENTE or orden.estado != 'created':
        return None
    return orden.checkout_url


def conciliar(orden):
    """Consulta la orden en Mercado Pago y registra el resultado. Se puede repetir sin acreditar dos veces."""
    if not orden.mp_id or orden.modo != 'test':
        raise mp.MPError('No existe una orden de prueba para consultar.')
    datos = mp.consultar(settings.MP_ACCESS_TOKEN, settings.MP_TEST_USER_ID, orden.mp_id)
    with transaction.atomic():
        s = Suscripcion.objects.select_for_update().get(pk=orden.pago.suscripcion_id)
        pago = PagoMembresia.objects.select_for_update().get(pk=orden.pago_id)
        orden.estado = str(datos.get('status') or 'unknown')[:40]
        orden.save(update_fields=['estado', 'actualizada'])
        if mp.acreditada(datos, orden.mp_id, pago.referencia, pago.monto):
            if pago.estado != EstadoPago.PENDIENTE:
                return pago
            if s.estado in servicios.ESTADOS_PAGABLES and s.plan_id == pago.plan_id:
                return servicios.confirmar_pago(pago, aprobado=True)
            # El dinero llegó, pero la membresía cambió mientras tanto: no se activa sola.
            pago.estado, pago.en_revision, pago.fecha_pago = EstadoPago.APROBADO, True, timezone.now()
            pago.save(update_fields=['estado', 'en_revision', 'fecha_pago'])
        elif (pago.estado == EstadoPago.APROBADO and datos.get('external_reference') == str(pago.referencia)
              and (orden.estado in DEVUELTA or datos.get('status_detail') in DEVUELTA)):
            pago.en_revision = True
            pago.save(update_fields=['en_revision'])
    return pago
