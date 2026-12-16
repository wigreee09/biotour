"""Afiliación: Planes, solicitudes de afiliación y enlaces de corrección."""
from django.apps import AppConfig


class AfiliacionConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'apps.afiliacion'
    label = 'afiliacion'
    verbose_name = 'Afiliación'
