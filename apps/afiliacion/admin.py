from django.contrib import admin

from .models import EnlaceCorreccion, Plan, SolicitudAfiliacion


@admin.register(Plan)
class PlanAdmin(admin.ModelAdmin):
    list_display = ('codigo', 'nombre', 'precio_mensual', 'dias_prueba', 'activo')


class EnlaceInline(admin.TabularInline):
    model = EnlaceCorreccion
    extra = 0
    readonly_fields = ('token', 'usado', 'fecha_creacion', 'fecha_uso')


@admin.register(SolicitudAfiliacion)
class SolicitudAdmin(admin.ModelAdmin):
    list_display = ('nombre_emprendimiento', 'situacion_tributaria', 'plan', 'estado', 'modalidad_aprobada',
                    'fecha_postulacion')
    list_filter = ('estado', 'situacion_tributaria', 'modalidad_aprobada', 'plan', 'comuna')
    search_fields = ('nombre_emprendimiento', 'nombre_responsable', 'rut_solicitante', 'email_contacto')
    inlines = [EnlaceInline]
