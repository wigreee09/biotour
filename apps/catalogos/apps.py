"""Catálogos del portal: Comunas, categorías, intereses y políticas de cancelación."""
from django.apps import AppConfig


class CatalogosConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'apps.catalogos'
    label = 'catalogos'
    verbose_name = 'Catálogos del portal'
