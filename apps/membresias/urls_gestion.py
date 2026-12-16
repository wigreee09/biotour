"""Rutas de la gestión de emprendedores (dentro del panel: /panel/emprendimientos/)."""
from django.urls import path

from . import views_gestion

app_name = 'gestion'

urlpatterns = [
    path('', views_gestion.lista, name='lista'),
    path('<int:pk>/', views_gestion.detalle, name='detalle'),
    path('<int:pk>/accion/', views_gestion.accion, name='accion'),
]
