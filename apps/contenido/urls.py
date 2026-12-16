"""Rutas del contenido del portal (dentro del panel: /panel/contenido/)."""
from django.urls import path

from . import views

app_name = 'contenido'

urlpatterns = [
    path('', views.panel, name='panel'),
    path('archivo/<int:pk>/alternar/', views.alternar_contenido, name='alternar_contenido'),
    path('evento/<int:pk>/alternar/', views.alternar_evento, name='alternar_evento'),
    path('destacado/<int:pk>/alternar/', views.alternar_destacado, name='alternar_destacado'),
]

