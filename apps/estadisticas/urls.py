"""Rutas del módulo Estadísticas (dentro del panel de BioTour: /panel/estadisticas/)."""
from django.urls import path

from . import views

app_name = 'estadisticas'

urlpatterns = [
    path('', views.panel_estadisticas, name='panel'),
]

