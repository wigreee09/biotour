"""Panel de estadísticas de BioTour (solo administradores)."""
from django.shortcuts import render

from apps.cuentas.permisos import solo_administrador

from .servicios import PERIODOS, resumen


@solo_administrador
def panel_estadisticas(request):
    try:
        dias = int(request.GET.get('dias', 30))
    except ValueError:
        dias = 30
    if dias not in PERIODOS:
        dias = 30
    contexto = resumen(dias)
    contexto.update({'seccion': 'estadisticas', 'periodos': PERIODOS})
    return render(request, 'panel/estadisticas.html', contexto)
