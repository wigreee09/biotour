"""Integración con Google Calendar por enlace ICS (sección 7.14)."""
import secrets

from django.db import models

from apps.catalogo.models import Emprendimiento


def nuevo_token():
    return secrets.token_urlsafe(32)


class CalendarioIcs(models.Model):
    """Enlace secreto que Google Calendar lee: /api/reservas/v1/calendario/{token}.ics (DEBE)."""

    emprendimiento = models.OneToOneField(Emprendimiento, on_delete=models.CASCADE,
                                          related_name="calendario_ics")
    token = models.CharField(max_length=64, unique=True, default=nuevo_token)
    creado_en = models.DateTimeField(auto_now_add=True)
    regenerado_en = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = "calendario_ics"

    def __str__(self):
        return f"ICS {self.emprendimiento}"
