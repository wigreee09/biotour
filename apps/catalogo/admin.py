from django.contrib import admin

from .models import Actividad, Modalidad, ServicioAdicional

# El emprendimiento y sus fotos se administran en apps.emprendimientos.


@admin.register(ServicioAdicional)
class ServicioAdicionalAdmin(admin.ModelAdmin):
    list_display = ("nombre", "emprendimiento", "precio", "tipo_cobro", "activo")
    filter_horizontal = ("modalidades",)


admin.site.register(Actividad)
admin.site.register(Modalidad)
