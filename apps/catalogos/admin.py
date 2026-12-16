from django.contrib import admin

from .models import Categoria, Comuna, Interes, PoliticaCancelacion, TramoCancelacion


@admin.register(Comuna)
class ComunaAdmin(admin.ModelAdmin):
    list_display = ('nombre', 'sector_principal', 'etapa', 'activa')
    list_filter = ('activa', 'etapa')


class TramoInline(admin.TabularInline):
    model = TramoCancelacion
    extra = 0


@admin.register(PoliticaCancelacion)
class PoliticaAdmin(admin.ModelAdmin):
    inlines = [TramoInline]


admin.site.register(Categoria)
admin.site.register(Interes)
