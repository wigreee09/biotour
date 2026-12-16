"""Calidad: Seguimiento de emprendimientos con baja calificación."""
from django.apps import AppConfig


class CalidadConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'apps.calidad'
    label = 'calidad'
    verbose_name = 'Calidad'
