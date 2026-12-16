"""Modelos del módulo Catálogos: datos de referencia que administra BioTour."""
from django.db import models
from django.db.models import Q


class Comuna(models.Model):
    id_comuna = models.AutoField(primary_key=True)
    codigo = models.CharField(max_length=25, unique=True, null=True, blank=True,
                              help_text='Código que usa el módulo de Reservas (ej.: SANTA_JUANA)')
    nombre = models.CharField(max_length=80, unique=True)
    sector_principal = models.CharField(max_length=80, null=True, blank=True)
    etapa = models.PositiveSmallIntegerField(default=1, help_text='Etapa del despliegue territorial de BioTour')
    activa = models.BooleanField(default=True)

    class Meta:
        db_table = 'comuna'
        ordering = ['nombre']

    def __str__(self):
        return self.nombre


class Categoria(models.Model):
    id_categoria = models.AutoField(primary_key=True)
    nombre = models.CharField(max_length=60, unique=True)
    icono = models.CharField(max_length=40, null=True, blank=True)

    class Meta:
        db_table = 'categoria'
        ordering = ['nombre']
        verbose_name = 'categoría'

    def __str__(self):
        return self.nombre


class Interes(models.Model):
    id_interes = models.AutoField(primary_key=True)
    nombre = models.CharField(max_length=60, unique=True)

    class Meta:
        db_table = 'interes'
        ordering = ['nombre']
        verbose_name = 'interés'
        verbose_name_plural = 'intereses'

    def __str__(self):
        return self.nombre


class PoliticaCancelacion(models.Model):
    id_politica = models.AutoField(primary_key=True)
    nombre = models.CharField(max_length=20, unique=True)
    descripcion = models.TextField(null=True, blank=True)

    class Meta:
        db_table = 'politica_cancelacion'
        verbose_name = 'política de cancelación'
        verbose_name_plural = 'políticas de cancelación'

    def __str__(self):
        return self.nombre

    @property
    def codigo(self):
        """FLEXIBLE, MODERADA o ESTRICTA: así la nombra el módulo de Reservas."""
        return self.nombre.upper()


class TramoCancelacion(models.Model):
    id_tramo = models.AutoField(primary_key=True)
    politica = models.ForeignKey(PoliticaCancelacion, on_delete=models.CASCADE, db_column='id_politica',
                                 related_name='tramos')
    horas_antes = models.PositiveIntegerField(help_text='Desde cuántas horas antes del servicio aplica el tramo')
    porcentaje_reembolso = models.PositiveSmallIntegerField()

    class Meta:
        db_table = 'tramo_cancelacion'
        ordering = ['politica', '-horas_antes']
        verbose_name = 'tramo de cancelación'
        verbose_name_plural = 'tramos de cancelación'
        constraints = [
            models.CheckConstraint(condition=Q(porcentaje_reembolso__gte=0, porcentaje_reembolso__lte=100),
                                   name='chk_tramo_porcentaje'),
            models.UniqueConstraint(fields=['politica', 'horas_antes'], name='uq_tramo_politica_horas'),
        ]

    def __str__(self):
        return f'{self.politica}: {self.horas_antes} h o más → {self.porcentaje_reembolso} %'
