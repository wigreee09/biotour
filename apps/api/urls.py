"""Rutas de la API de integración con el módulo de Reservas (/api/v1/)."""
from django.urls import path

from . import views

app_name = 'api'

urlpatterns = [
    path('estado/', views.estado, name='estado'),
    path('emprendimientos/', views.emprendimientos, name='emprendimientos'),
    path('emprendimientos/<int:pk>/', views.emprendimiento, name='emprendimiento'),
]
