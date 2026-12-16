"""Panel de BioTour: cambios propuestos por los prestadores, respuestas y revisiones de reseñas."""
from django.contrib import messages
from django.core.exceptions import ValidationError
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from apps.calificaciones.models import Evaluacion
from apps.cuentas.permisos import solo_administrador
from apps.emprendedor.models import SolicitudCambio

from . import cambios as servicio


@solo_administrador
def cambios(request):
    estado = request.GET.get('estado', SolicitudCambio.Estado.PENDIENTE)
    if estado not in SolicitudCambio.Estado.values:
        estado = SolicitudCambio.Estado.PENDIENTE
    lista = list(SolicitudCambio.objects.filter(estado=estado)
                 .select_related('emprendimiento', 'emprendedor', 'revisado_por')[:100])
    for s in lista:
        s.filas = servicio.comparacion(s)
        s.foto = servicio.foto(s) if estado == SolicitudCambio.Estado.PENDIENTE else None
        s.pide_precio = s.tipo == 'CAMBIO_PLAN' and servicio.Plan.objects.filter(
            pk=s.datos_nuevos.get('plan_id'), precio_mensual__isnull=True).exists()
    return render(request, 'panel/cambios.html', {
        'seccion': 'cambios', 'cambios': lista, 'estado': estado, 'estados': SolicitudCambio.Estado.choices,
        'respuestas': servicio.respuestas_pendientes(), 'revisiones': servicio.revisiones_pendientes(),
    })


def _resolver(request, accion, mensaje):
    try:
        accion()
        messages.success(request, mensaje)
    except ValidationError as error:
        messages.error(request, ' '.join(error.messages))
    return redirect('panel:cambios')


@require_POST
@solo_administrador
def cambio_resolver(request, pk):
    get_object_or_404(SolicitudCambio, pk=pk)
    if request.POST.get('accion') == 'aprobar':
        precio = request.POST.get('precio', '')
        return _resolver(request, lambda: servicio.aprobar(
            pk, request.user, int(precio) if precio.isdigit() and int(precio) > 0 else None), 'Cambio aprobado y aplicado.')
    return _resolver(request, lambda: servicio.rechazar(pk, request.user, request.POST.get('motivo')),
                     'Cambio rechazado. Se avisó al prestador.')


@require_POST
@solo_administrador
def respuesta_resolver(request, pk):
    evaluacion = get_object_or_404(Evaluacion, pk=pk)
    publicar = request.POST.get('accion') == 'publicar'
    return _resolver(request, lambda: servicio.moderar_respuesta(evaluacion, request.user, publicar),
                     'Respuesta publicada.' if publicar else 'Respuesta rechazada.')


@require_POST
@solo_administrador
def revision_resolver(request, pk):
    evaluacion = get_object_or_404(Evaluacion, pk=pk)
    mantener = request.POST.get('accion') == 'mantener'
    return _resolver(request, lambda: servicio.resolver_revision(evaluacion, request.user, mantener,
                                                                 request.POST.get('motivo', '')),
                     'La reseña se mantiene publicada.' if mantener else 'La reseña fue retirada.')
