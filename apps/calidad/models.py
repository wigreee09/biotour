"""
Modelos del módulo Calidad:
- Reseñas que escriben los viajeros en el módulo de Reservas y que BioTour modera antes de publicar (CC-14).
- Seguimiento de emprendimientos con baja calificación (CC-12).
"""
from django.conf import settings
from django.db import models
from django.db.models import F, Q
from django.utils import timezone


class EstadoResena(models.TextChoices):
    PENDIENTE = 'PENDIENTE', 'Por revisar'
    PUBLICADA = 'PUBLICADA', 'Publicada'
    RECHAZADA = 'RECHAZADA', 'Rechazada'


class Resena(models.Model):
    id_resena = models.AutoField(primary_key=True)
    emprendimiento = models.ForeignKey('emprendimientos.Emprendimiento', on_delete=models.CASCADE,
                                       db_column='id_emprendimiento', related_name='resenas')
    id_reserva_externa = models.CharField(max_length=40, unique=True,
                                          help_text='Identificador de la reserva en el módulo de Reservas')
    nombre_viajero = models.CharField(max_length=60, help_text='Nombre que se muestra públicamente')
    calificacion = models.PositiveSmallIntegerField()
    comentario = models.TextField(max_length=2000, blank=True)
    estado = models.CharField(max_length=10, choices=EstadoResena.choices, default=EstadoResena.PENDIENTE)
    motivo_rechazo = models.CharField(max_length=200, null=True, blank=True)
    fecha_recepcion = models.DateTimeField(default=timezone.now)
    fecha_moderacion = models.DateTimeField(null=True, blank=True)
    admin_moderador = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True,
                                        blank=True, db_column='id_admin_moderador', related_name='+')

    class Meta:
        db_table = 'resena'
        ordering = ['-fecha_recepcion']
        verbose_name = 'reseña'
        verbose_name_plural = 'reseñas'
        indexes = [models.Index(fields=['estado', 'fecha_recepcion'], name='idx_resena_estado_fecha')]
        constraints = [
            models.CheckConstraint(condition=Q(calificacion__gte=1, calificacion__lte=5), name='chk_resena_calificacion'),
            models.CheckConstraint(condition=Q(estado__in=EstadoResena.values), name='chk_resena_estado'),
        ]

    def __str__(self):
        return f'{self.emprendimiento} · {self.calificacion}★ · {self.get_estado_display()}'


class EstadoSeguimiento(models.TextChoices):
    EN_SEGUIMIENTO = 'EN_SEGUIMIENTO', 'En seguimiento'
    RECUPERADO = 'RECUPERADO', 'Recuperado'
    DADO_DE_BAJA = 'DADO_DE_BAJA', 'Dado de baja'


class SeguimientoCalidad(models.Model):
    id_seguimiento = models.AutoField(primary_key=True)
    emprendimiento = models.ForeignKey('emprendimientos.Emprendimiento', on_delete=models.CASCADE,
                                       db_column='id_emprendimiento', related_name='seguimientos')
    calificacion_detectada = models.DecimalField(max_digits=2, decimal_places=1)
    fecha_inicio = models.DateField()
    fecha_limite = models.DateField(help_text='30 días para mejorar')
    estado = models.CharField(max_length=15, choices=EstadoSeguimiento.choices,
                              default=EstadoSeguimiento.EN_SEGUIMIENTO)
    observacion = models.TextField(null=True, blank=True)

    class Meta:
        db_table = 'seguimiento_calidad'
        ordering = ['-fecha_inicio']
        verbose_name = 'seguimiento de calidad'
        verbose_name_plural = 'seguimientos de calidad'
        constraints = [
            models.CheckConstraint(condition=Q(estado__in=EstadoSeguimiento.values), name='chk_seguimiento_estado'),
            models.CheckConstraint(condition=Q(fecha_limite__gte=F('fecha_inicio')), name='chk_seguimiento_fechas'),
        ]
