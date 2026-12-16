"""Rutas del módulo Cuentas."""
from django.contrib.auth import views as auth_views
from django.urls import path, reverse_lazy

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
    # Enlace que recibe el emprendedor aprobado para crear su contraseña (enlace firmado y de un solo uso).
    path('crear-clave/<uidb64>/<token>/',
         auth_views.PasswordResetConfirmView.as_view(
             template_name='cuentas/crear_clave.html',
             success_url=reverse_lazy('cuentas:clave_creada')),
         name='crear_clave'),
    path('crear-clave/listo/',
         auth_views.PasswordResetCompleteView.as_view(template_name='cuentas/clave_creada.html'),
         name='clave_creada'),
]

