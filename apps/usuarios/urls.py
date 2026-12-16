from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView

from . import views

urlpatterns = [
    path("auth/registro/", views.RegistroView.as_view(), name="registro"),
    path("auth/login/", views.LoginView.as_view(), name="login"),
    path("auth/desde-sesion/", views.DesdeSesionView.as_view(), name="desde_sesion"),
    path("auth/refresh/", TokenRefreshView.as_view(), name="refresh"),
    path("auth/logout/", views.LogoutView.as_view(), name="logout"),
    path("auth/me/", views.MeView.as_view(), name="me"),
    path("auth/cambiar-password/", views.CambiarPasswordView.as_view(), name="cambiar_password"),
    path("auth/aceptar-terminos/", views.AceptarTerminosView.as_view(), name="aceptar_terminos"),
    path("auth/compromiso-calidad/", views.CompromisoCalidadView.as_view(),
         name="compromiso_calidad"),
]
