from django.contrib import admin

from .models import PagoMembresia, Suscripcion


class PagoInline(admin.TabularInline):
    model = PagoMembresia
    extra = 0
    readonly_fields = ('tipo', 'periodo', 'monto', 'pasarela', 'id_transaccion_pasarela', 'estado', 'fecha_pago')


@admin.register(Suscripcion)
class SuscripcionAdmin(admin.ModelAdmin):
    list_display = ('emprendimiento', 'plan', 'estado', 'fecha_fin_prueba', 'proximo_vencimiento')
    list_filter = ('estado', 'plan')
    inlines = [PagoInline]
