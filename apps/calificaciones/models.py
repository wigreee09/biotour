"""Evaluaciones verificadas (sección 7.11). Una por reserva.

BioTour las modera en su panel como reseñas (apps.calidad.Resena): la evaluación guarda el detalle del
viajero y la respuesta del prestador; la reseña, lo que se revisa y se publica en el Portal.
"""
from django.conf import settings
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models

from apps.catalogo.models import Emprendimiento
from apps.reservas.models import Reserva

ESTRELLAS = [MinValueValidator(1), MaxValueValidator(5)]


class Evaluacion(models.Model):
    class Moderacion(models.TextChoices):
        PENDIENTE = "PENDIENTE", "Pendiente de moderación"
        PUBLICADA = "PUBLICADA", "Publicada"
        RECHAZADA = "RECHAZADA", "Rechazada"

    reserva = models.OneToOneField(Reserva, on_delete=models.PROTECT, related_name="evaluacion")
    emprendimiento = models.ForeignKey(Emprendimiento, on_delete=models.CASCADE,
                                       related_name="evaluaciones")
    viajero = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT,
                                related_name="evaluaciones")
    resena = models.OneToOneField("calidad.Resena", on_delete=models.SET_NULL, null=True, blank=True,
                                  related_name="evaluacion")

    calificacion_general = models.PositiveSmallIntegerField(validators=ESTRELLAS)
    atencion = models.PositiveSmallIntegerField(null=True, blank=True, validators=ESTRELLAS)
    limpieza = models.PositiveSmallIntegerField(null=True, blank=True, validators=ESTRELLAS)
    cumplimiento = models.PositiveSmallIntegerField(null=True, blank=True, validators=ESTRELLAS)
    calidad_seguridad = models.PositiveSmallIntegerField(null=True, blank=True,
                                                         validators=ESTRELLAS)
    precio_calidad = models.PositiveSmallIntegerField(null=True, blank=True,
                                                      validators=ESTRELLAS)
    comentario = models.TextField(max_length=2000, blank=True)

    estado_moderacion = models.CharField(max_length=10, choices=Moderacion.choices,
                                         default=Moderacion.PENDIENTE)
    motivo_moderacion = models.TextField(blank=True)
    moderada_por = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
                                     null=True, blank=True, related_name="+")
    moderada_en = models.DateTimeField(null=True, blank=True)
    alerta_palabras = models.BooleanField(default=False)

    respuesta_prestador = models.TextField(max_length=2000, blank=True)
    respuesta_estado = models.CharField(max_length=10, choices=Moderacion.choices, blank=True)
    respuesta_en = models.DateTimeField(null=True, blank=True)

    revision_solicitada = models.BooleanField(default=False)
    motivo_revision = models.TextField(blank=True)
    revision_resuelta_en = models.DateTimeField(null=True, blank=True)

    creada_en = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "evaluacion"
        ordering = ["-creada_en"]
        verbose_name = "evaluación"
        verbose_name_plural = "evaluaciones"
        indexes = [
            models.Index(fields=["emprendimiento", "estado_moderacion"],
                         name="eval_emp_estado_idx"),
            models.Index(fields=["estado_moderacion", "creada_en"], name="eval_estado_creada_idx"),
        ]
        constraints = [
            models.CheckConstraint(condition=models.Q(calificacion_general__gte=1,
                                                      calificacion_general__lte=5),
                                   name="eval_general_1_5"),
        ]

    def __str__(self):
        return f"{self.reserva} · {self.calificacion_general}★"
