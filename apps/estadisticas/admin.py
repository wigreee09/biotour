from django.contrib import admin

from .models import RegistroBusqueda, RegistroVisita


@admin.register(RegistroVisita)
class RegistroVisitaAdmin(admin.ModelAdmin):
    list_display = ('fecha_hora', 'emprendimiento', 'comuna', 'idioma')
    list_filter = ('comuna', 'idioma')
    date_hierarchy = 'fecha_hora'


@admin.register(RegistroBusqueda)
class RegistroBusquedaAdmin(admin.ModelAdmin):
    list_display = ('fecha_hora', 'comuna', 'categoria', 'presupuesto_max', 'personas', 'cantidad_resultados')
    list_filter = ('comuna', 'categoria')
    date_hierarchy = 'fecha_hora'
