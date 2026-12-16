from django.urls import path

from . import views as v

e = "emprendedor/"
urlpatterns = [
    path(f"{e}resumen/", v.ResumenView.as_view()),
    path(f"{e}solicitudes/", v.SolicitudesView.as_view()),
    path(f"{e}solicitudes/<int:pk>/", v.SolicitudDetalleView.as_view()),
    path(f"{e}solicitudes/<int:pk>/aceptar/", v.AceptarView.as_view()),
    path(f"{e}solicitudes/<int:pk>/rechazar/", v.RechazarView.as_view()),
    path(f"{e}reservas/<int:pk>/cancelar/", v.CancelarReservaView.as_view()),
    path(f"{e}reservas/<int:pk>/pago-recibido/", v.PagoRecibidoView.as_view()),
    path(f"{e}reservas/<int:pk>/reembolso-realizado/", v.ReembolsoRealizadoView.as_view()),
    path(f"{e}emprendimientos/", v.EmprendimientosView.as_view()),
    path(f"{e}emprendimientos/<int:pk>/", v.EmprendimientoView.as_view()),
    path(f"{e}emprendimientos/<int:pk>/modalidades/", v.ModalidadesView.as_view()),
    path(f"{e}emprendimientos/<int:pk>/modalidades/<int:mid>/", v.ModalidadView.as_view()),
    path(f"{e}emprendimientos/<int:pk>/adicionales/", v.AdicionalesView.as_view()),
    path(f"{e}emprendimientos/<int:pk>/adicionales/<int:aid>/", v.AdicionalView.as_view()),
    path(f"{e}emprendimientos/<int:pk>/calendario-ics/", v.CalendarioIcsView.as_view()),
    path(f"{e}emprendimientos/<int:pk>/calendario-ics/regenerar/", v.RegenerarIcsView.as_view()),
    path(f"{e}modalidades/<int:mid>/calendario/", v.CalendarioView.as_view()),
    path(f"{e}modalidades/<int:mid>/calendario/bloquear/", v.BloquearView.as_view()),
    path(f"{e}modalidades/<int:mid>/calendario/habilitar/", v.HabilitarView.as_view()),
    path(f"{e}cambios/", v.CambiosView.as_view()),
    path(f"{e}cambios/fotografia/", v.CambioFotoView.as_view()),
    path(f"{e}evaluaciones/", v.EvaluacionesView.as_view()),
    path(f"{e}evaluaciones/<int:pk>/responder/", v.ResponderEvaluacionView.as_view()),
    path(f"{e}evaluaciones/<int:pk>/solicitar-revision/", v.SolicitarRevisionView.as_view()),
    path(f"{e}suscripcion/", v.SuscripcionView.as_view()),
    path(f"{e}suscripcion/no-renovar/", v.NoRenovarView.as_view()),
    path(f"{e}suscripcion/renovar/", v.RenovarView.as_view()),
    path(f"{e}suscripcion/cambiar-plan/", v.CambiarPlanView.as_view()),
    path(f"{e}planes/", v.PlanesView.as_view()),
]
