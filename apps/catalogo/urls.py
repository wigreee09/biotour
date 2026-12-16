from django.urls import path

from . import views

urlpatterns = [
    path("catalogos/", views.CatalogosView.as_view(), name="catalogos"),
    path("emprendimientos/", views.EmprendimientosView.as_view(), name="emprendimientos"),
    path("emprendimientos/<int:pk>/", views.EmprendimientoDetalleView.as_view(),
         name="emprendimiento_detalle"),
    path("emprendimientos/<int:pk>/evaluaciones/", views.EvaluacionesPublicasView.as_view(),
         name="emprendimiento_evaluaciones"),
    path("modalidades/<int:pk>/disponibilidad/", views.DisponibilidadView.as_view(),
         name="modalidad_disponibilidad"),
]
