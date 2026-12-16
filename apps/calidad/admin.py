from django.contrib import admin

from .models import Resena, SeguimientoCalidad


@admin.register(Resena)
class ResenaAdmin(admin.ModelAdmin):
    list_display = ('emprendimiento', 'nombre_viajero', 'calificacion', 'estado', 'fecha_recepcion')
    list_filter = ('estado', 'calificacion')
    search_fields = ('emprendimiento__nombre', 'nombre_viajero', 'comentario')


@admin.register(SeguimientoCalidad)
class SeguimientoCalidadAdmin(admin.ModelAdmin):
    list_display = ('emprendimiento', 'calificacion_detectada', 'fecha_inicio', 'fecha_limite', 'estado')
    list_filter = ('estado',)
