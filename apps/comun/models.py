"""Notificaciones y registro de actividad (secciones 8.2 y 8.3), en MySQL."""
from django.conf import settings
from django.db import models


class Notificacion(models.Model):
    """Aviso en la campana: para un usuario o para todos los de un rol ("ADMIN")."""

    destinatario = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
                                     null=True, blank=True, related_name="notificaciones")
    destinatario_rol = models.CharField(max_length=15, blank=True)
    tipo = models.CharField(max_length=40)
    titulo = models.CharField(max_length=150)
    mensaje = models.TextField()
    enlace = models.CharField(max_length=255, blank=True)
    datos = models.JSONField(default=dict, blank=True)
    leida = models.BooleanField(default=False)
    creado_en = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "notificacion"
        ordering = ["-creado_en"]
        verbose_name_plural = "notificaciones"
        indexes = [
            models.Index(fields=["destinatario", "leida", "-creado_en"], name="notif_usuario_idx"),
            models.Index(fields=["destinatario_rol", "leida", "-creado_en"], name="notif_rol_idx"),
        ]
        constraints = [
            models.CheckConstraint(
                condition=models.Q(destinatario__isnull=False) | ~models.Q(destinatario_rol=""),
                name="notif_con_destinatario"),
        ]

    def __str__(self):
        return self.titulo


class RegistroActividad(models.Model):
    """Bitácora de acciones (solo se agregan filas). Sin datos personales ni bancarios."""

    usuario = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True,
                                blank=True, related_name="+")
    rol = models.CharField(max_length=15, blank=True)
    accion = models.CharField(max_length=60)
    entidad = models.CharField(max_length=40, blank=True)
    entidad_id = models.PositiveBigIntegerField(null=True, blank=True)
    detalle = models.JSONField(default=dict, blank=True)
    ip = models.GenericIPAddressField(null=True, blank=True)
    fecha = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "registro_actividad"
        ordering = ["-fecha"]
        verbose_name_plural = "registro de actividad"
        indexes = [
            models.Index(fields=["accion", "-fecha"], name="actividad_accion_idx"),
            models.Index(fields=["entidad", "entidad_id"], name="actividad_entidad_idx"),
        ]

    def __str__(self):
        return f"{self.fecha:%Y-%m-%d %H:%M} {self.accion}"
