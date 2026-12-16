from django.urls import path

from . import views

urlpatterns = [
    path("reservas/cotizar/", views.CotizarView.as_view(), name="cotizar"),
    path("reservas/", views.ReservasView.as_view(), name="reservas"),
    path("reservas/mias/", views.MisReservasView.as_view(), name="mis_reservas"),
    path("reservas/<int:pk>/", views.ReservaDetalleView.as_view(), name="reserva_detalle"),
    path("reservas/<int:pk>/cancelacion/", views.SimularCancelacionView.as_view(),
         name="reserva_simular_cancelacion"),
    path("reservas/<int:pk>/cancelar/", views.CancelarView.as_view(), name="reserva_cancelar"),
    path("reservas/<int:pk>/evaluacion/", views.EvaluarView.as_view(), name="reserva_evaluar"),
    path("evaluaciones/mias/", views.MisEvaluacionesView.as_view(), name="mis_evaluaciones"),
]
