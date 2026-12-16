"""Propuestas de cambio que BioTour aprueba (sección 8.1, decisión D-01)."""
from django.conf import settings
from django.db import models

from apps.catalogo.models import Emprendimiento, Modalidad


class SolicitudCambio(models.Model):
    """El emprendedor propone; el administrador (otro equipo) aprueba o rechaza y aplica."""

    class Tipo(models.TextChoices):
        INFORMACION_PUBLICA = "INFORMACION_PUBLICA", "Información del emprendimiento"
        DATOS_BANCARIOS = "DATOS_BANCARIOS", "Datos bancarios"
        FOTOGRAFIA = "FOTOGRAFIA", "Nueva fotografía"
        ELIMINAR_FOTOGRAFIA = "ELIMINAR_FOTOGRAFIA", "Eliminar fotografía"
        CAMBIO_PLAN = "CAMBIO_PLAN", "Cambio de plan"

    class Estado(models.TextChoices):
        PENDIENTE = "PENDIENTE", "En revisión"
        APROBADA = "APROBADA", "Aprobada"
        RECHAZADA = "RECHAZADA", "Rechazada"

    emprendedor = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
                                    related_name="solicitudes_cambio")
    emprendimiento = models.ForeignKey(Emprendimiento, on_delete=models.CASCADE, null=True,
                                       blank=True, related_name="solicitudes_cambio")
    modalidad = models.ForeignKey(Modalidad, on_delete=models.SET_NULL, null=True, blank=True,
                                  related_name="+")
    tipo = models.CharField(max_length=20, choices=Tipo.choices)
    # Valores en JSON porque cada tipo trae campos distintos. Los bancarios van cifrados.
    datos_actuales = models.JSONField(null=True, blank=True)
    datos_nuevos = models.JSONField()
    comentario_emprendedor = models.TextField(blank=True)
    estado = models.CharField(max_length=10, choices=Estado.choices, default=Estado.PENDIENTE)
    comentario_admin = models.TextField(blank=True)
    revisado_por = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
                                     null=True, blank=True, related_name="+")
    creado_en = models.DateTimeField(auto_now_add=True)
    revisado_en = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = "solicitud_cambio"
        ordering = ["-creado_en"]
        verbose_name_plural = "solicitudes de cambio"
        indexes = [
            models.Index(fields=["estado", "-creado_en"], name="cambio_estado_idx"),
            models.Index(fields=["emprendedor", "tipo", "estado"], name="cambio_emprendedor_idx"),
        ]

    def __str__(self):
        return f"{self.get_tipo_display()} · {self.get_estado_display()}"
