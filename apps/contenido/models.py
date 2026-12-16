"""Modelos del módulo Contenido: portada (video y fotos de BioTour), banners y eventos."""
from django.db import models
from django.db.models import F, Q

from apps.emprendimientos.models import TipoMedio, ruta_archivo


class SeccionContenido(models.TextChoices):
    PORTADA = 'PORTADA', 'Portada del inicio'
    BANNER = 'BANNER', 'Banner'
    SECCION = 'SECCION', 'Imagen de sección'


class ContenidoPortal(models.Model):
    id_contenido = models.AutoField(primary_key=True)
    seccion = models.CharField(max_length=20, choices=SeccionContenido.choices)
    tipo = models.CharField(max_length=6, choices=TipoMedio.choices)
    archivo = models.FileField(upload_to=ruta_archivo('portal'), max_length=255, unique=True,
                               db_column='clave_objeto')
    titulo = models.CharField(max_length=120, null=True, blank=True)
    activo = models.BooleanField(default=True)
    orden = models.PositiveSmallIntegerField(default=0)

    class Meta:
        db_table = 'contenido_portal'
        ordering = ['seccion', 'orden']
        verbose_name = 'contenido del portal'
        verbose_name_plural = 'contenidos del portal'
        constraints = [
            models.CheckConstraint(condition=Q(seccion__in=SeccionContenido.values), name='chk_contenido_seccion'),
            models.CheckConstraint(condition=Q(tipo__in=TipoMedio.values), name='chk_contenido_tipo'),
        ]


class Evento(models.Model):
    id_evento = models.AutoField(primary_key=True)
    comuna = models.ForeignKey('catalogos.Comuna', on_delete=models.PROTECT, db_column='id_comuna')
    titulo = models.CharField(max_length=120)
    descripcion = models.TextField(null=True, blank=True)
    fecha_inicio = models.DateField()
    fecha_fin = models.DateField(null=True, blank=True)
    publicado = models.BooleanField(default=False)

    class Meta:
        db_table = 'evento'
        ordering = ['fecha_inicio']
        constraints = [
            models.CheckConstraint(condition=Q(fecha_fin__isnull=True) | Q(fecha_fin__gte=F('fecha_inicio')),
                                   name='chk_evento_fechas'),
        ]

    def __str__(self):
        return self.titulo
