"""Rutas del módulo Emprendimientos."""
from django.urls import path

from . import views

app_name = 'emprendimientos'

urlpatterns = [
    path('', views.buscador, name='buscar'),
    path('descubrir/', views.descubrir, name='descubrir'),
    path('<int:pk>/', views.ficha, name='ficha'),
]
