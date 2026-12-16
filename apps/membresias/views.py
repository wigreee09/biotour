"""Membresías: "Mi membresía" para el emprendedor, pago, y panel de ingresos para BioTour."""
import json
from datetime import datetime, time, timedelta

from django.conf import settings
from django.contrib import messages
from django.core.exceptions import ValidationError
from django.db.models import Count, Sum
from django.http import Http404, HttpResponse, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST

from apps.cuentas.permisos import solo_administrador, solo_emprendedor

from . import mp, ordenes, servicios
from .models import EstadoPago, EstadoSuscripcion, OrdenPago, PagoMembresia, Suscripcion
from .pasarela import PasarelaMercadoPago


@solo_emprendedor
def mi_membresia(request):
    servicios.actualizar_vencimientos()
    suscripciones = (Suscripcion.objects.filter(emprendimiento__emprendedor=request.user)
                     .select_related('emprendimiento', 'plan'))
    return render(request, 'membresias/mi_membresia.html',
                  {'suscripciones': suscripciones, 'hoy': timezone.localdate(),
                   'pagables': servicios.ESTADOS_PAGABLES})


@require_POST
@solo_emprendedor
def pagar(request, pk):
    s = get_object_or_404(Suscripcion, pk=pk, emprendimiento__emprendedor=request.user)
    try:
        if ordenes.activo():
            return redirect('membresias:pago_mp', referencia=ordenes.preparar_pago(s).referencia)
        _, url = servicios.iniciar_pago(s)
    except ValidationError as error:
        messages.error(request, ' '.join(error.messages))
        return redirect('membresias:mi_membresia')
    return redirect(url)


@solo_emprendedor
def pago_simulado(request, pk):
    """Pantalla que reemplaza a la pasarela real cuando PASARELA_PAGO=SIMULADA."""
    if settings.PASARELA_PAGO != 'SIMULADA':
        raise Http404
    pago = get_object_or_404(PagoMembresia, pk=pk, suscripcion__emprendimiento__emprendedor=request.user,
                             pasarela='SIMULADA')
    if request.method == 'POST':
        servicios.confirmar_pago(pago, aprobado=request.POST.get('resultado') == 'aprobar')
        return redirect('membresias:retorno_pago', pk=pago.pk)
    return render(request, 'membresias/pago_simulado.html', {'pago': pago})


@solo_emprendedor
def retorno_pago(request, pk):
    pago = get_object_or_404(PagoMembresia, pk=pk, suscripcion__emprendimiento__emprendedor=request.user)
    if pago.estado == EstadoPago.APROBADO:
        messages.success(request, 'Pago aprobado. ¡Tu membresía está activa!')
    elif pago.estado == EstadoPago.RECHAZADO:
        messages.error(request, 'El pago fue rechazado. Puedes intentarlo nuevamente.')
    else:
        messages.info(request, 'Tu pago está en proceso. Te avisaremos cuando se confirme.')
    return redirect('membresias:mi_membresia')


# --- Mercado Pago de prueba (órdenes) ---------------------------------------------------
def _mi_pago(request, referencia):
    return get_object_or_404(PagoMembresia.objects.select_related('plan', 'suscripcion__emprendimiento'),
                             referencia=referencia, pasarela=ordenes.PASARELA,
                             suscripcion__emprendimiento__emprendedor=request.user)


@solo_emprendedor
def pago_mp(request, referencia):
    """Detalle del pago: abre Mercado Pago en otra ventana y espera la confirmación del servidor."""
    pago = _mi_pago(request, referencia)
    return render(request, 'membresias/pago_mp.html', {'pago': pago, 'orden': pago.ordenes.last(),
                                                       'activo': ordenes.activo()})


@require_POST
@solo_emprendedor
def pago_mp_abrir(request, referencia):
    pago = _mi_pago(request, referencia)
    if not ordenes.activo():
        raise Http404
    url = None
    try:
        url = ordenes.abrir_orden(pago)
    except mp.MPError as error:
        messages.error(request, str(error))
    return redirect(url or reverse('membresias:pago_mp', args=[referencia]))


@require_POST
@solo_emprendedor
def pago_mp_estado(request, referencia):
    """Consulta que hace la página mientras se paga. El resultado siempre viene de Mercado Pago."""
    pago = _mi_pago(request, referencia)
    orden = pago.ordenes.last()
    if pago.estado == EstadoPago.PENDIENTE and ordenes.activo() and orden and orden.mp_id:
        try:
            if (timezone.now() - orden.actualizada).total_seconds() >= 3:  # evita consultas repetidas
                pago = ordenes.conciliar(orden)
        except mp.MPError as error:
            return JsonResponse({'error': str(error)}, status=502)
    respuesta = JsonResponse({
        'estado': 'REVISION' if pago.en_revision else pago.estado, 'orden': orden.estado if orden else '',
        'cerrada': bool(orden and orden.cerrada)})
    respuesta['Cache-Control'] = 'no-store'
    return respuesta


@csrf_exempt
@require_POST
def webhook_ordenes(request):
    """Aviso firmado de Mercado Pago (opcional, necesita una dirección pública). Solo provoca una consulta."""
    mp_id = request.GET.get('data.id', '')
    if not ordenes.activo() or not mp.firma_valida(
            settings.MP_WEBHOOK_SECRET, request.headers.get('x-signature', ''),
            request.headers.get('x-request-id', ''), mp_id):
        return HttpResponse(status=401)
    try:
        aviso = json.loads(request.body)
        valido = aviso['type'] in ('order', 'orders') and str(aviso['data']['id']).lower() == mp_id.lower()
    except (ValueError, KeyError, TypeError):
        valido = False
    if not valido:
        return HttpResponse(status=400)
    orden = OrdenPago.objects.filter(modo='test', mp_id__iexact=mp_id).first()
    if not orden:
        return HttpResponse(status=503)  # Mercado Pago volverá a avisar
    try:
        ordenes.conciliar(orden)
    except mp.MPError:
        return HttpResponse(status=503)
    return HttpResponse(status=200)


@csrf_exempt
@require_POST
def webhook_mercadopago(request):
    """Aviso de Mercado Pago. Se consulta el estado real del pago a Mercado Pago antes de registrar nada."""
    id_pago_mp = request.GET.get('data.id') or request.GET.get('id')
    if not id_pago_mp:
        return HttpResponse(status=200)
    referencia, estado = PasarelaMercadoPago().consultar_estado(id_pago_mp)
    pago = PagoMembresia.objects.filter(pk=referencia).first()
    if pago and estado in (EstadoPago.APROBADO, EstadoPago.RECHAZADO):
        servicios.confirmar_pago(pago, aprobado=estado == EstadoPago.APROBADO)
    return HttpResponse(status=200)


@solo_administrador
def panel(request):
    """Ingresos de BioTour por membresías. Nunca muestra ventas ni reservas de los emprendedores."""
    servicios.actualizar_vencimientos()
    hoy = timezone.localdate()
    inicio_mes = hoy.replace(day=1)
    # Se compara con fecha y hora (no con __date) porque MySQL/MariaDB sin tablas de zonas horarias
    # devuelve NULL al convertir la hora y el ingreso del mes quedaba en $0.
    desde_inicio_mes = timezone.make_aware(datetime.combine(inicio_mes, time.min))
    aprobados = PagoMembresia.objects.filter(estado=EstadoPago.APROBADO)
    activas = Suscripcion.objects.filter(estado=EstadoSuscripcion.ACTIVA).select_related('plan')
    por_estado = {e: 0 for e in EstadoSuscripcion.values}
    for fila in Suscripcion.objects.values('estado').annotate(total=Count('id_suscripcion')):
        por_estado[fila['estado']] = fila['total']
    return render(request, 'panel/membresias.html', {
        'seccion': 'membresias',
        'ingresos_mes': aprobados.filter(fecha_pago__gte=desde_inicio_mes).aggregate(t=Sum('monto'))['t'] or 0,
        'ingresos_total': aprobados.aggregate(t=Sum('monto'))['t'] or 0,
        'ingreso_mensual_recurrente': sum(s.monto_mensual or 0 for s in activas),
        'por_estado': [(EstadoSuscripcion(e).label, t) for e, t in por_estado.items()],
        'por_vencer': (Suscripcion.objects.filter(estado=EstadoSuscripcion.EN_PRUEBA,
                                                  fecha_fin_prueba__lte=hoy + timedelta(days=7))
                       .select_related('emprendimiento', 'plan').order_by('fecha_fin_prueba')),
        'vencidas': Suscripcion.objects.filter(estado=EstadoSuscripcion.VENCIDA).select_related('emprendimiento', 'plan'),
        'pagos': PagoMembresia.objects.select_related('suscripcion__emprendimiento', 'plan')[:20],
    })
