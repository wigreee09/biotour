"""API de integración: API REST para el módulo de Reservas."""
from django.apps import AppConfig


class ApiConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'apps.api'
    label = 'api'
    verbose_name = 'API de integración'
