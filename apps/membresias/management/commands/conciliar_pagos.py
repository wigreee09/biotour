"""Consulta en Mercado Pago las órdenes de prueba pendientes y registra las acreditadas.

Uso:  python manage.py conciliar_pagos   (por ejemplo, si el emprendedor cerró la página antes de tiempo)
"""
from django.core.management.base import BaseCommand

from apps.membresias import mp, ordenes
from apps.membresias.models import EstadoPago, OrdenPago


class Command(BaseCommand):
    help = 'Consulta las órdenes pendientes de Mercado Pago de prueba.'

    def handle(self, *args, **opciones):
        if not ordenes.activo():
            self.stdout.write('Solo disponible con PASARELA_PAGO=MERCADO_PAGO_TEST.')
            return
        pendientes = OrdenPago.objects.filter(modo='test', mp_id__isnull=False, pago__estado=EstadoPago.PENDIENTE)
        for orden in pendientes.exclude(estado__in=OrdenPago.CERRADAS):
            try:
                pago = ordenes.conciliar(orden)
                self.stdout.write(f'{pago.referencia}: {pago.get_estado_display()}')
            except mp.MPError as error:
                self.stderr.write(f'{orden.pk}: {error}')
