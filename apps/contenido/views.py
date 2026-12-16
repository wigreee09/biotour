"""Panel de BioTour: contenido del portal (portada, destacados y eventos)."""
from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from apps.cuentas.permisos import solo_administrador
from apps.emprendimientos.models import EstadoEmprendimiento, Emprendimiento

from .forms import ContenidoForm, EventoForm
from .models import ContenidoPortal, Evento


@solo_administrador
def panel(request):
    form_contenido = ContenidoForm(prefix='c')
    form_evento = EventoForm(prefix='e')
    if request.method == 'POST' and request.POST.get('formulario') == 'contenido':
        form_contenido = ContenidoForm(request.POST, request.FILES, prefix='c')
        if form_contenido.is_valid():
            form_contenido.save()
            messages.success(request, 'El archivo se subió y ya está en la portada.')
            return redirect('contenido:panel')
    elif request.method == 'POST' and request.POST.get('formulario') == 'evento':
        form_evento = EventoForm(request.POST, prefix='e')
        if form_evento.is_valid():
            form_evento.save()
            messages.success(request, 'Evento guardado.')
            return redirect('contenido:panel')
    return render(request, 'panel/contenido.html', {
        'seccion': 'contenido',
        'contenidos': ContenidoPortal.objects.all(),
        'eventos': Evento.objects.select_related('comuna').order_by('-fecha_inicio'),
        'emprendimientos': Emprendimiento.objects.filter(estado=EstadoEmprendimiento.PUBLICADO).order_by('nombre'),
        'form_contenido': form_contenido, 'form_evento': form_evento,
    })


@require_POST
@solo_administrador
def alternar_contenido(request, pk):
    c = get_object_or_404(ContenidoPortal, pk=pk)
    c.activo = not c.activo
    c.save(update_fields=['activo'])
    return redirect('contenido:panel')


@require_POST
@solo_administrador
def alternar_evento(request, pk):
    e = get_object_or_404(Evento, pk=pk)
    e.publicado = not e.publicado
    e.save(update_fields=['publicado'])
    return redirect('contenido:panel')


@require_POST
@solo_administrador
def alternar_destacado(request, pk):
    e = get_object_or_404(Emprendimiento, pk=pk, estado=EstadoEmprendimiento.PUBLICADO)
    e.destacado = not e.destacado
    e.save(update_fields=['destacado'])
    return redirect('contenido:panel')
