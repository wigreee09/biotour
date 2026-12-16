"""Portal público: Páginas públicas para el viajero."""
from django.apps import AppConfig


class PortalConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'apps.portal'
    label = 'portal'
    verbose_name = 'Portal público'
