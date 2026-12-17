"""Rutas del módulo Cuentas."""
from django.contrib.auth import views as auth_views
from django.urls import path

from . import views
from .forms import IngresoForm

app_name = 'cuentas'

urlpatterns = [
    path('ingresar/', auth_views.LoginView.as_view(template_name='cuentas/login.html',
                                                   authentication_form=IngresoForm), name='login'),
    path('salir/', auth_views.LogoutView.as_view(), name='logout'),
    # Registro del viajero y confirmación de su correo (HU-07).
    path('registro/', views.registro, name='registro'),
    path('verificar/<uidb64>/<token>/', views.verificar_correo, name='verificar_correo'),
    # Para quien no recibió un correo u olvidó su contraseña.
    path('reenviar/', views.reenviar_correo, name='reenviar_correo'),
    path('olvide-clave/', views.olvide_clave, name='olvide_clave'),
    # Enlace firmado y de un solo uso: el emprendedor aprobado crea su contraseña, o alguien cambia la que olvidó.
    path('crear-clave/<uidb64>/<token>/', views.CrearClaveView.as_view(), name='crear_clave'),
    path('crear-clave/listo/',
         auth_views.PasswordResetCompleteView.as_view(template_name='cuentas/clave_creada.html'),
         name='clave_creada'),
]

