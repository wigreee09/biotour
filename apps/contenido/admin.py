from django.contrib import admin

from .models import ContenidoPortal, Evento


@admin.register(ContenidoPortal)
class ContenidoPortalAdmin(admin.ModelAdmin):
    list_display = ('seccion', 'tipo', 'titulo', 'activo', 'orden')
    list_filter = ('seccion', 'tipo', 'activo')


@admin.register(Evento)
class EventoAdmin(admin.ModelAdmin):
    list_display = ('titulo', 'comuna', 'fecha_inicio', 'fecha_fin', 'publicado')
    list_filter = ('publicado', 'comuna')
