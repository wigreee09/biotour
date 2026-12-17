"""Rutas del panel de BioTour."""
from django.urls import include, path

from . import views, views_cambios

app_name = 'panel'

urlpatterns = [
    path('', views.inicio, name='inicio'),
    path('solicitudes/', views.solicitudes, name='solicitudes'),
    path('solicitudes/<int:pk>/', views.solicitud_detalle, name='solicitud'),
    path('solicitudes/<int:pk>/resolver/', views.solicitud_resolver, name='solicitud_resolver'),
    path('solicitudes/<int:pk>/reenviar/', views.solicitud_reenviar, name='solicitud_reenviar'),
    # Lo que proponen los prestadores desde el Espacio Emprendedor.
    path('cambios/', views_cambios.cambios, name='cambios'),
    path('cambios/<int:pk>/resolver/', views_cambios.cambio_resolver, name='cambio_resolver'),
    path('cambios/respuesta/<int:pk>/', views_cambios.respuesta_resolver, name='respuesta_resolver'),
    path('cambios/revision/<int:pk>/', views_cambios.revision_resolver, name='revision_resolver'),
    # Estadísticas de visitas, búsquedas y solicitudes (T13).
    path('estadisticas/', include('apps.estadisticas.urls')),
]
