"""Vistas públicas de afiliación: formulario de postulación con elección de plan."""
from django.shortcuts import redirect, render

from .forms import SolicitudAfiliacionForm
from .models import Plan
from .servicios import registrar_solicitud


def afiliate(request):
    formulario = SolicitudAfiliacionForm(request.POST or None)
    if request.method == 'POST' and formulario.is_valid():
        solicitud = registrar_solicitud(formulario)
        request.session['solicitud_enviada'] = solicitud.nombre_emprendimiento
        return redirect('afiliacion:enviada')
    return render(request, 'afiliacion/formulario.html',
                  {'form': formulario, 'planes': Plan.objects.filter(activo=True)})


def enviada(request):
    nombre = request.session.pop('solicitud_enviada', None)
    if not nombre:
        return redirect('afiliacion:afiliate')
    return render(request, 'afiliacion/solicitud_enviada.html', {'nombre': nombre})
