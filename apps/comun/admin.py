from django.contrib import admin

from .models import RegistroActividad

# Los avisos personales no se registran aquí: nombran reservas, y BioTour no ve reservas individuales.


@admin.register(RegistroActividad)
class RegistroActividadAdmin(admin.ModelAdmin):
    list_display = ["fecha", "accion", "usuario", "rol", "entidad", "entidad_id"]
    list_filter = ["accion", "rol"]
    readonly_fields = [f.name for f in RegistroActividad._meta.fields]  # bitácora: solo lectura

    def get_queryset(self, request):
        return super().get_queryset(request).exclude(entidad="reserva")
