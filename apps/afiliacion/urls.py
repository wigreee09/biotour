"""Rutas del módulo Afiliación."""
from django.urls import path

from . import views, views_correccion

app_name = 'afiliacion'

urlpatterns = [
    # Formulario público de afiliación con elección de plan (T07).
    path('', views.afiliate, name='afiliate'),
    path('enviada/', views.enviada, name='enviada'),
    # Corrección de una solicitud observada con enlace de un solo uso (T09).
    path('corregir/<uuid:token>/', views_correccion.corregir_solicitud, name='corregir'),
    path('corregir/enviada/', views_correccion.correccion_enviada, name='correccion_enviada'),
]
