"""Modelos del módulo Estadísticas: visitas y búsquedas del portal (datos anónimos)."""
from django.db import models
from django.utils import timezone


class RegistroVisita(models.Model):
    id_visita = models.BigAutoField(primary_key=True)
    emprendimiento = models.ForeignKey('emprendimientos.Emprendimiento', on_delete=models.SET_NULL, null=True,
                                       blank=True, db_column='id_emprendimiento')
    comuna = models.ForeignKey('catalogos.Comuna', on_delete=models.SET_NULL, null=True, blank=True,
                               db_column='id_comuna')
    idioma = models.CharField(max_length=2, null=True, blank=True)
    fecha_hora = models.DateTimeField(default=timezone.now, db_index=True)

    class Meta:
        db_table = 'registro_visita'


class RegistroBusqueda(models.Model):
    id_busqueda = models.BigAutoField(primary_key=True)
    comuna = models.ForeignKey('catalogos.Comuna', on_delete=models.SET_NULL, null=True, blank=True,
                               db_column='id_comuna')
    categoria = models.ForeignKey('catalogos.Categoria', on_delete=models.SET_NULL, null=True, blank=True,
                                  db_column='id_categoria')
    intereses = models.JSONField(default=list, blank=True)
    presupuesto_max = models.PositiveIntegerField(null=True, blank=True)
    personas = models.PositiveSmallIntegerField(null=True, blank=True)
    cantidad_resultados = models.PositiveIntegerField()
    fecha_hora = models.DateTimeField(default=timezone.now, db_index=True)

    class Meta:
        db_table = 'registro_busqueda'
