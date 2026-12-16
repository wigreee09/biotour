"""Rutas del módulo Calidad: panel de reseñas, panel de calidad y entrada de reseñas desde Reservas."""
from django.urls import path

from . import api, views

app_name = 'calidad'

urlpatterns = [
    path('panel/resenas/', views.resenas, name='resenas'),
    path('panel/resenas/<int:pk>/moderar/', views.moderar, name='moderar'),
    path('panel/calidad/', views.seguimientos, name='seguimientos'),
    path('panel/calidad/<int:pk>/cerrar/', views.cerrar_seguimiento, name='cerrar_seguimiento'),
    path('api/v1/resenas/', api.recibir, name='api_resenas'),
]
