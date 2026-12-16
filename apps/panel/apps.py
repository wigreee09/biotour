"""Panel de BioTour: Panel de administración de BioTour."""
from django.apps import AppConfig


class PanelConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'apps.panel'
    label = 'panel'
    verbose_name = 'Panel de BioTour'
