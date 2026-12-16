"""Catálogo reservable (secciones 7.3 a 7.8). El emprendimiento y sus fotos son los del Portal.

emprendimiento 1─N modalidad 1─N disponibilidad
emprendimiento 1─N servicio_adicional N─M modalidad (adicional_modalidad)
emprendimiento 1─N media_emprendimiento (opcionalmente ligada a una modalidad)
emprendimiento N─M actividad (emprendimiento_actividad)
"""
from django.core.validators import MinValueValidator
from django.db import models
from django.db.models import Q

from apps.emprendimientos.models import (Emprendimiento, EstadoEmprendimiento,
                                         MediaEmprendimiento as Foto)

__all__ = ["Actividad", "Disponibilidad", "Emprendimiento", "Foto", "Modalidad",
           "ServicioAdicional", "q_reservable"]


def q_reservable(prefijo=""):
    """Misma regla que el Portal (apps.api.serializers.acepta_reservas): recibe reservas solo si es
    formal, está publicado y su membresía no está vencida, oculta ni cancelada."""
    return (Q(**{f"{prefijo}estado": EstadoEmprendimiento.PUBLICADO,
                 f"{prefijo}tipo_formalizacion": "FORMAL"})
            & ~Q(**{f"{prefijo}suscripcion__estado__in": ["VENCIDA", "OCULTA", "CANCELADA"]}))


class Actividad(models.Model):
    """Actividades para el filtro del catálogo (trekking, pesca, kayak...)."""

    nombre = models.CharField(max_length=80, unique=True)
    activo = models.BooleanField(default=True)

    class Meta:
        db_table = "actividad"
        ordering = ["nombre"]
        verbose_name_plural = "actividades"

    def __str__(self):
        return self.nombre


class Modalidad(models.Model):
    """Alternativa reservable dentro del emprendimiento (cabaña 4p, circuito 300 m...).

    Cada modalidad es UNA unidad reservable por día (decisión D-02).
    """

    class TipoPrecio(models.TextChoices):
        POR_PERSONA_NOCHE = "POR_PERSONA_NOCHE", "por persona / noche"
        POR_NOCHE = "POR_NOCHE", "por noche"
        POR_PERSONA = "POR_PERSONA", "por persona"
        POR_GRUPO = "POR_GRUPO", "por grupo"

    emprendimiento = models.ForeignKey(Emprendimiento, on_delete=models.CASCADE,
                                       related_name="modalidades")
    nombre = models.CharField(max_length=120)
    descripcion = models.TextField(blank=True)
    caracteristicas = models.TextField(blank=True)
    precio = models.PositiveIntegerField(validators=[MinValueValidator(1)], db_index=True)
    tipo_precio = models.CharField(max_length=18, choices=TipoPrecio.choices)
    capacidad_minima = models.PositiveSmallIntegerField(default=1,
                                                        validators=[MinValueValidator(1)])
    capacidad_maxima = models.PositiveSmallIntegerField(validators=[MinValueValidator(1)])
    duracion_minutos = models.PositiveIntegerField(null=True, blank=True)
    hora_inicio = models.TimeField(null=True, blank=True)
    activo = models.BooleanField(default=True)
    orden = models.PositiveSmallIntegerField(default=0)
    creado_en = models.DateTimeField(auto_now_add=True)
    actualizado_en = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "modalidad"
        ordering = ["emprendimiento", "orden", "precio"]
        verbose_name_plural = "modalidades"
        indexes = [models.Index(fields=["emprendimiento", "activo"], name="mod_emp_activo_idx")]
        constraints = [
            models.CheckConstraint(condition=Q(precio__gt=0), name="mod_precio_positivo"),
            models.CheckConstraint(condition=Q(capacidad_minima__lte=models.F("capacidad_maxima")),
                                   name="mod_capacidad_valida"),
        ]

    def __str__(self):
        return f"{self.emprendimiento} · {self.nombre}"

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        self.emprendimiento.recalcular_precio_desde()

    def delete(self, *args, **kwargs):
        emprendimiento = self.emprendimiento
        resultado = super().delete(*args, **kwargs)
        emprendimiento.recalcular_precio_desde()
        return resultado


class ServicioAdicional(models.Model):
    """Tinaja, desayuno, traslado, arriendo de equipo... (sección 7.5)."""

    class TipoCobro(models.TextChoices):
        POR_RESERVA = "POR_RESERVA", "por reserva"
        POR_PERSONA = "POR_PERSONA", "por persona"
        POR_NOCHE = "POR_NOCHE", "por noche"
        POR_PERSONA_NOCHE = "POR_PERSONA_NOCHE", "por persona / noche"
        POR_UNIDAD = "POR_UNIDAD", "por unidad"

    emprendimiento = models.ForeignKey(Emprendimiento, on_delete=models.CASCADE,
                                       related_name="adicionales")
    nombre = models.CharField(max_length=120)
    descripcion = models.TextField(blank=True)
    precio = models.PositiveIntegerField(validators=[MinValueValidator(1)])
    tipo_cobro = models.CharField(max_length=18, choices=TipoCobro.choices)
    cantidad_maxima = models.PositiveSmallIntegerField(null=True, blank=True)
    activo = models.BooleanField(default=True)
    modalidades = models.ManyToManyField(Modalidad, blank=True, related_name="adicionales",
                                         db_table="adicional_modalidad")
    creado_en = models.DateTimeField(auto_now_add=True)
    actualizado_en = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "servicio_adicional"
        ordering = ["emprendimiento", "nombre"]
        verbose_name = "servicio adicional"
        verbose_name_plural = "servicios adicionales"
        constraints = [
            models.CheckConstraint(condition=Q(precio__gt=0), name="adic_precio_positivo"),
        ]

    def __str__(self):
        return f"{self.nombre} ({self.emprendimiento})"


class Disponibilidad(models.Model):
    """Estado de un día de una modalidad. Un día SIN fila está LIBRE.

    UNIQUE(modalidad, fecha) es la última barrera contra reservas solapadas (RNF-04).
    """

    class Estado(models.TextChoices):
        LIBRE = "LIBRE", "Libre"
        BLOQUEADA = "BLOQUEADA", "Bloqueada"
        RESERVADA = "RESERVADA", "Reservada"

    class Origen(models.TextChoices):
        MANUAL = "MANUAL", "Manual"
        RESERVA = "RESERVA", "Reserva"
        GOOGLE = "GOOGLE", "Google Calendar"

    modalidad = models.ForeignKey(Modalidad, on_delete=models.CASCADE,
                                  related_name="disponibilidad")
    fecha = models.DateField()
    estado = models.CharField(max_length=10, choices=Estado.choices)
    reserva = models.ForeignKey("reservas.Reserva", on_delete=models.CASCADE, null=True,
                                blank=True, related_name="dias")
    origen = models.CharField(max_length=8, choices=Origen.choices, default=Origen.MANUAL)
    creado_en = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "disponibilidad"
        ordering = ["modalidad", "fecha"]
        verbose_name_plural = "disponibilidad"
        constraints = [
            models.UniqueConstraint(fields=["modalidad", "fecha"],
                                    name="disp_modalidad_fecha_uniq"),
        ]
        # Regla "RESERVADA siempre con reserva" se valida en reservas.services: un CHECK
        # en la base choca con el borrado en cascada de Django en MySQL/MariaDB.

    def __str__(self):
        return f"{self.modalidad} {self.fecha} {self.estado}"
