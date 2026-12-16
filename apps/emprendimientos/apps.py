"""Emprendimientos: Emprendimientos formales e informales, fotos, videos y documentos."""
from django.apps import AppConfig


class EmprendimientosConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'apps.emprendimientos'
    label = 'emprendimientos'
    verbose_name = 'Emprendimientos'
