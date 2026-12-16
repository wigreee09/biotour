"""Rutas del módulo Membresías."""
from django.urls import path

from . import views

app_name = 'membresias'

urlpatterns = [
    path('mi-membresia/', views.mi_membresia, name='mi_membresia'),
    path('<int:pk>/pagar/', views.pagar, name='pagar'),
    path('pago/<int:pk>/simulado/', views.pago_simulado, name='pago_simulado'),
    path('pago/<int:pk>/retorno/', views.retorno_pago, name='retorno_pago'),
    # Mercado Pago de prueba (PASARELA_PAGO=MERCADO_PAGO_TEST)
    path('pago/<uuid:referencia>/', views.pago_mp, name='pago_mp'),
    path('pago/<uuid:referencia>/abrir/', views.pago_mp_abrir, name='pago_mp_abrir'),
    path('pago/<uuid:referencia>/estado/', views.pago_mp_estado, name='pago_mp_estado'),
    path('webhook/mercadopago/ordenes/', views.webhook_ordenes, name='webhook_ordenes'),
    path('webhook/mercadopago/', views.webhook_mercadopago, name='webhook_mercadopago'),
    # Panel de BioTour: membresías e ingresos (solo administradores).
    path('panel/', views.panel, name='panel'),
]
