"""Panel de BioTour: gestión de emprendedores (ocultar, cancelar suscripción y reactivar)."""
from django.contrib import messages
from django.core.exceptions import ValidationError
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from apps.afiliacion.models import Modalidad
from apps.cuentas.permisos import solo_administrador
from apps.emprendimientos.models import EstadoEmprendimiento, Emprendimiento

from . import gestion
from .forms import MotivoForm
from .models import EstadoSuscripcion


@solo_administrador
def lista(request):
    estado = request.GET.get('estado', '')
    modalidad = request.GET.get('modalidad', '')
    texto = request.GET.get('q', '').strip()
    consulta = Emprendimiento.objects.select_related('comuna', 'suscripcion', 'suscripcion__plan', 'emprendedor')
    if estado in EstadoEmprendimiento.values:
        consulta = consulta.filter(estado=estado)
    if modalidad in Modalidad.values:
        consulta = consulta.filter(tipo_formalizacion=modalidad)
    if texto:
        consulta = consulta.filter(Q(nombre__icontains=texto) | Q(emprendedor__nombre__icontains=texto))
    return render(request, 'panel/emprendimientos_lista.html', {
        'seccion': 'emprendimientos', 'emprendimientos': consulta.order_by('nombre'),
        'estado': estado, 'modalidad': modalidad, 'q': texto,
        'estados': EstadoEmprendimiento.choices, 'modalidades': Modalidad.choices,
    })


@solo_administrador
def detalle(request, pk):
    e = get_object_or_404(Emprendimiento.objects.select_related('suscripcion', 'suscripcion__plan', 'emprendedor'),
                          pk=pk)
    return render(request, 'panel/emprendimiento_gestion.html', {
        'seccion': 'emprendimientos', 'e': e, 's': e.suscripcion, 'form': MotivoForm(),
        'publicado': e.estado == EstadoEmprendimiento.PUBLICADO,
        'dado_de_baja': e.estado == EstadoEmprendimiento.DADO_DE_BAJA,
        'estados_suscripcion': EstadoSuscripcion,
    })


@require_POST
@solo_administrador
def accion(request, pk):
    e = get_object_or_404(Emprendimiento, pk=pk)
    tipo = request.POST.get('accion')
    try:
        if tipo == 'reactivar':
            gestion.reactivar(e, request.user)
            messages.success(request, f'{e.nombre} vuelve a estar publicado.')
        else:
            form = MotivoForm(request.POST)
            if not form.is_valid():
                raise ValidationError('Elige un motivo.')
            motivo = form.cleaned_data['motivo']
            if tipo == 'ocultar':
                gestion.ocultar(e, request.user, motivo)
                messages.success(request, f'{e.nombre} quedó oculto en el portal.')
            elif tipo == 'cancelar':
                gestion.cancelar_suscripcion(e, request.user, motivo)
                messages.success(request, f'Se canceló la suscripción de {e.nombre}.')
            else:
                raise ValidationError('Acción no válida.')
    except ValidationError as error:
        messages.error(request, ' '.join(error.messages))
    return redirect('gestion:detalle', pk=pk)
