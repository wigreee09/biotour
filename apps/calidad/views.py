"""Panel de BioTour: reseñas por revisar y seguimiento de baja calificación."""
from django.contrib import messages
from django.core.exceptions import ValidationError
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from apps.cuentas.permisos import solo_administrador
from apps.membresias import gestion

from . import resenas as servicio
from .alertas import MIN_RESENAS, UMBRAL
from .models import EstadoResena, EstadoSeguimiento, Resena, SeguimientoCalidad


@solo_administrador
def resenas(request):
    estado = request.GET.get('estado', EstadoResena.PENDIENTE)
    consulta = Resena.objects.select_related('emprendimiento')
    if estado in EstadoResena.values:
        consulta = consulta.filter(estado=estado)
    return render(request, 'panel/resenas.html', {
        'seccion': 'resenas', 'resenas': consulta, 'estado': estado, 'estados': EstadoResena.choices,
        'pendientes': Resena.objects.filter(estado=EstadoResena.PENDIENTE).count(),
    })


@require_POST
@solo_administrador
def moderar(request, pk):
    resena = get_object_or_404(Resena, pk=pk)
    try:
        if request.POST.get('accion') == 'publicar':
            servicio.publicar(resena, request.user)
            messages.success(request, 'Reseña publicada.')
        elif request.POST.get('accion') == 'rechazar':
            servicio.rechazar(resena, request.user, request.POST.get('motivo', ''))
            messages.success(request, 'Reseña rechazada.')
        else:
            raise ValidationError('Acción no válida.')
    except ValidationError as error:
        messages.error(request, ' '.join(error.messages))
    return redirect('calidad:resenas')


@solo_administrador
def seguimientos(request):
    hoy = timezone.localdate()
    return render(request, 'panel/calidad.html', {
        'seccion': 'calidad', 'hoy': hoy, 'umbral': UMBRAL, 'min_resenas': MIN_RESENAS,
        'abiertos': SeguimientoCalidad.objects.filter(estado=EstadoSeguimiento.EN_SEGUIMIENTO)
                                              .select_related('emprendimiento').order_by('fecha_limite'),
        'cerrados': SeguimientoCalidad.objects.exclude(estado=EstadoSeguimiento.EN_SEGUIMIENTO)
                                              .select_related('emprendimiento')[:20],
    })


@require_POST
@solo_administrador
def cerrar_seguimiento(request, pk):
    s = get_object_or_404(SeguimientoCalidad, pk=pk, estado=EstadoSeguimiento.EN_SEGUIMIENTO)
    observacion = request.POST.get('observacion', '').strip()[:500] or None
    try:
        if request.POST.get('accion') == 'recuperado':
            s.estado = EstadoSeguimiento.RECUPERADO
            messages.success(request, f'{s.emprendimiento.nombre} quedó como recuperado.')
        elif request.POST.get('accion') == 'baja':
            gestion.cancelar_suscripcion(s.emprendimiento, request.user, 'Incumplimiento de calidad')
            s.estado = EstadoSeguimiento.DADO_DE_BAJA
            messages.success(request, f'{s.emprendimiento.nombre} fue dado de baja.')
        else:
            raise ValidationError('Acción no válida.')
        s.observacion = observacion
        s.save(update_fields=['estado', 'observacion'])
    except ValidationError as error:
        messages.error(request, ' '.join(error.messages))
    return redirect('calidad:seguimientos')
