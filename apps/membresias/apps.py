"""Membresías: Suscripciones y pagos de membresía (Mercado Pago)."""
from django.apps import AppConfig


class MembresiasConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'apps.membresias'
    label = 'membresias'
    verbose_name = 'Membresías'
