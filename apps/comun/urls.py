from django.urls import path

from .views import SaludView
from .views_notificaciones import MarcarLeidaView, MarcarTodasView, NotificacionesView

urlpatterns = [
    path("salud/", SaludView.as_view(), name="salud"),
    path("notificaciones/", NotificacionesView.as_view(), name="notificaciones"),
    path("notificaciones/marcar-todas/", MarcarTodasView.as_view(), name="notificaciones_todas"),
    path("notificaciones/<int:pk>/leida/", MarcarLeidaView.as_view(), name="notificacion_leida"),
]
