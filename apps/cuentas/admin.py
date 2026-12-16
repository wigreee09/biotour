from django.contrib import admin

from .models import Usuario


@admin.register(Usuario)
class UsuarioAdmin(admin.ModelAdmin):
    list_display = ('nombre', 'email', 'rol', 'correo_verificado', 'bloqueado', 'activo', 'fecha_creacion')
    list_filter = ('rol', 'bloqueado', 'activo')
    search_fields = ('nombre', 'email')
    exclude = ('password',)
