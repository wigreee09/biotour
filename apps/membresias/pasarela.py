"""
Pasarela de pago de membresías, intercambiable (CC-08).

El resto del sistema solo usa obtener_pasarela(). La pasarela se elige en el .env con PASARELA_PAGO:
- SIMULADA (por defecto): para desarrollo, pruebas y demostraciones. No mueve dinero.
- MERCADO_PAGO_TEST: Mercado Pago de prueba con órdenes, según la guía del docente (ver ordenes.py y mp.py).
- MERCADO_PAGO: usa el SDK oficial con el MERCADOPAGO_ACCESS_TOKEN del .env (nunca en el código).
Cambiar de proveedor significa agregar una clase nueva con los mismos dos métodos.
"""
import uuid

from django.conf import settings
from django.urls import reverse


class PasarelaSimulada:
    nombre = 'SIMULADA'

    def crear_cobro(self, pago):
        """Devuelve (id de la transacción, dirección a la que se envía al emprendedor para pagar)."""
        id_transaccion = f'SIM-{uuid.uuid4().hex[:12]}'
        return id_transaccion, reverse('membresias:pago_simulado', args=[pago.pk])

    def consultar_estado(self, id_transaccion):
        return None  # En la simulada el resultado lo decide la pantalla de pago simulado.


class PasarelaMercadoPago:
    nombre = 'MERCADO_PAGO'

    def __init__(self):
        import mercadopago
        if not settings.MERCADOPAGO_ACCESS_TOKEN:
            raise RuntimeError('Falta MERCADOPAGO_ACCESS_TOKEN en el .env')
        self.sdk = mercadopago.SDK(settings.MERCADOPAGO_ACCESS_TOKEN)

    def crear_cobro(self, pago):
        retorno = settings.SITIO_URL + reverse('membresias:retorno_pago', args=[pago.pk])
        preferencia = self.sdk.preference().create({
            'items': [{'title': f'Membresía BioTour · {pago.plan.nombre}', 'quantity': 1,
                       'currency_id': 'CLP', 'unit_price': int(pago.monto)}],
            'external_reference': str(pago.pk),
            'back_urls': {'success': retorno, 'failure': retorno, 'pending': retorno},
            'auto_return': 'approved',
            'notification_url': settings.SITIO_URL + reverse('membresias:webhook_mercadopago'),
        })['response']
        return preferencia['id'], preferencia['init_point']

    def consultar_estado(self, id_pago_mp):
        """Consulta a Mercado Pago el estado real del pago (no se confía en lo que llega por la URL)."""
        respuesta = self.sdk.payment().get(id_pago_mp)['response']
        estados = {'approved': 'APROBADO', 'rejected': 'RECHAZADO', 'cancelled': 'RECHAZADO'}
        return respuesta.get('external_reference'), estados.get(respuesta.get('status'), 'PENDIENTE')


def obtener_pasarela():
    if getattr(settings, 'PASARELA_PAGO', 'SIMULADA') == 'MERCADO_PAGO':
        return PasarelaMercadoPago()
    if settings.PASARELA_PAGO == 'MERCADO_PAGO_TEST':
        raise RuntimeError('En modo de prueba el pago se hace con apps/membresias/ordenes.py.')
    return PasarelaSimulada()
