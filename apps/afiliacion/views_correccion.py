"""Vista pública para corregir una solicitud observada con el enlace de un solo uso."""
from django.contrib import messages
from django.shortcuts import redirect, render

from .correccion import formulario_correccion, obtener_enlace_valido, reenviar_solicitud


def corregir_solicitud(request, token):
    enlace = obtener_enlace_valido(token)
    if enlace is None:
        return render(request, 'afiliacion/corregir.html', {'valido': False}, status=410)

    solicitud = enlace.solicitud
    Formulario = formulario_correccion(solicitud.campos_observados)
    formulario = Formulario(request.POST or None, instance=solicitud)

    if request.method == 'POST' and formulario.is_valid():
        try:
            reenviar_solicitud(token, formulario)
        except ValueError:
            return render(request, 'afiliacion/corregir.html', {'valido': False}, status=410)
        messages.success(request, 'Recibimos tu corrección. BioTour revisará nuevamente tu solicitud.')
        return redirect('afiliacion:correccion_enviada')

    return render(request, 'afiliacion/corregir.html',
                  {'valido': True, 'solicitud': solicitud, 'form': formulario})


def correccion_enviada(request):
    return render(request, 'afiliacion/correccion_enviada.html')
