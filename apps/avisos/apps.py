"""Avisos y auditoría: Notificaciones, registro de auditoría y configuración."""
from django.apps import AppConfig


class AvisosConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'apps.avisos'
    label = 'avisos'
    verbose_name = 'Avisos y auditoría'
