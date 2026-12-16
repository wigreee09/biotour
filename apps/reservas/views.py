"""API del VIAJERO (sección 9.3). Toda consulta se filtra por request.user: una reserva
ajena responde 404 (CP-22)."""
from django.shortcuts import get_object_or_404
from django.utils import timezone
from django.utils.dateparse import parse_date
from drf_spectacular.utils import extend_schema
from rest_framework import status
from rest_framework.exceptions import ValidationError
from rest_framework.generics import ListAPIView
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.catalogo.models import Modalidad, q_reservable
from apps.catalogo.serializers import FotoSerializer
from apps.comun.paginacion import PaginacionTabla
from apps.comun.permisos import EsViajero

from . import solicitudes
from .models import Reserva
from .serializers import EvaluacionSerializer, SolicitudSerializer
from .services import POLITICAS_DESCRIPCION


def _validacion(func, *args):
    try:
        return func(*args)
    except solicitudes.ErrorValidacion as exc:
        raise ValidationError(exc.errores)


def _desglose(cot):
    return {
        "noches": cot.noches,
        "subtotal_modalidad": cot.subtotal_modalidad,
        "adicionales": [{"id": linea["adicional"].id, "nombre": linea["adicional"].nombre,
                         "cantidad": linea["cantidad"],
                         "precio_unitario": linea["precio_unitario"],
                         "tipo_cobro": linea["tipo_cobro"], "subtotal": linea["subtotal"]}
                        for linea in cot.lineas_adicionales],
        "total_adicionales": cot.total_adicionales,
        "total_estimado": cot.total_estimado,
    }


@extend_schema(tags=["viajero"])
class CotizarView(APIView):
    """Desglose y total (no guarda). Público para mostrar el total en vivo en la ficha."""

    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request):
        p = request.query_params
        modalidad = get_object_or_404(Modalidad.objects.select_related("emprendimiento"),
                                      q_reservable("emprendimiento__"),
                                      pk=p.get("modalidad_id") or 0, activo=True)
        inicio = parse_date(p.get("fecha_inicio") or "")
        if not inicio:
            raise ValidationError({"fecha_inicio": ["Indica la fecha de inicio."]})
        try:
            personas = int(p.get("personas") or 0)
        except ValueError:
            personas = None
        pedidos = _validacion(solicitudes.parsear_adicionales, p.get("adicionales"))
        fin, _, cot, libres = _validacion(solicitudes.cotizar, modalidad, inicio,
                                          parse_date(p.get("fecha_fin") or ""), personas,
                                          pedidos)
        return Response({"fecha_inicio": inicio, "fecha_fin": fin, "disponible": libres,
                         **_desglose(cot)})


def _estado_visible(r):
    if r.finalizada:
        return "FINALIZADA", "Finalizada"
    textos = {"PENDIENTE": "Pendiente de respuesta", "CANCELADA_VIAJERO": "Cancelada por ti"}
    return r.estado, textos.get(r.estado, r.get_estado_display())


def reserva_resumen(r):
    emp = r.modalidad.emprendimiento
    portada = next((f for f in emp.fotos if f.modalidad_id is None), None)
    codigo, texto = _estado_visible(r)
    return {
        "id": r.id, "codigo": r.codigo,
        "emprendimiento": {"id": emp.id, "nombre": emp.nombre,
                           "comuna": emp.comuna.nombre, "tipo": emp.tipo,
                           "portada": FotoSerializer(portada).data if portada else None},
        "modalidad": {"id": r.modalidad_id, "nombre": r.modalidad.nombre},
        "fecha_inicio": r.fecha_inicio, "fecha_fin": r.fecha_fin,
        "cantidad_personas": r.cantidad_personas, "total_estimado": r.total_estimado,
        "estado": r.estado, "estado_visible": codigo, "estado_texto": texto,
        "motivo_rechazo": r.motivo_rechazo, "creada_en": r.creada_en,
        "puede_cancelar": r.estado in ("PENDIENTE", "ACEPTADA") and not r.finalizada
        and r.fecha_inicio >= timezone.localdate(),
        "puede_evaluar": solicitudes.puede_evaluar(r),
        "evaluada": hasattr(r, "evaluacion"),
    }


def reserva_detalle(r):
    datos = reserva_resumen(r)
    datos.update({
        "precio_unitario": r.precio_unitario, "tipo_precio": r.get_tipo_precio_display(),
        "subtotal_modalidad": r.subtotal_modalidad, "total_adicionales": r.total_adicionales,
        "adicionales": [{"nombre": a.adicional.nombre, "cantidad": a.cantidad,
                         "precio_unitario": a.precio_unitario,
                         "tipo_cobro": a.get_tipo_cobro_display(), "subtotal": a.subtotal}
                        for a in r.adicionales.all()],
        "mensaje_viajero": r.mensaje_viajero,
        "politica": {"codigo": r.politica_cancelacion,
                     **POLITICAS_DESCRIPCION[r.politica_cancelacion]},
        "hora_inicio_servicio": r.hora_inicio_servicio,
        "cancelada_en": r.cancelada_en, "motivo_cancelacion": r.motivo_cancelacion,
        "porcentaje_devolucion": r.porcentaje_devolucion,
        "estado_reembolso": r.estado_reembolso,
        "estado_reembolso_texto": r.get_estado_reembolso_display(),
        "pago_recibido": r.pago_recibido,
        "datos_privados": None,
    })
    # Revelación progresiva (T&C viajeros 5; CP-21 y CP-22): solo reservas ACEPTADAS.
    if r.estado == "ACEPTADA":
        emp = r.modalidad.emprendimiento
        perfil = getattr(emp.emprendedor, "perfil_emprendedor", None)
        datos["datos_privados"] = {
            "direccion_exacta": emp.direccion_exacta,
            "latitud": emp.latitud, "longitud": emp.longitud,
            "indicaciones_acceso": emp.indicaciones_acceso,
            "contacto": {"nombre": emp.emprendedor.nombre,
                         "telefono": perfil.telefono_contacto if perfil else "",
                         "correo": perfil.correo_contacto if perfil else emp.emprendedor.email},
            "datos_bancarios": {
                "banco": perfil.banco, "tipo_cuenta": perfil.tipo_cuenta,
                "numero_cuenta": perfil.numero_cuenta, "titular": perfil.titular,
                "rut_titular": perfil.rut_titular} if perfil else None,
        }
    return datos


def _mis_reservas(request):
    return (Reserva.objects.filter(viajero=request.user)
            .select_related("modalidad__emprendimiento__emprendedor__perfil_emprendedor",
                            "modalidad__emprendimiento__comuna", "evaluacion")
            .prefetch_related("modalidad__emprendimiento__medios", "adicionales__adicional"))


@extend_schema(tags=["viajero"])
class ReservasView(APIView):
    permission_classes = [EsViajero]

    @extend_schema(request=SolicitudSerializer)
    def post(self, request):
        ser = SolicitudSerializer(data=request.data)
        ser.is_valid(raise_exception=True)
        d = ser.validated_data
        pedidos = [(a["id"], a["cantidad"]) for a in d["adicionales"]]
        reserva = _validacion(solicitudes.crear_solicitud, request.user, d["modalidad_id"],
                              d["fecha_inicio"], d.get("fecha_fin"), d["cantidad_personas"],
                              pedidos, d.get("mensaje_viajero", ""))
        return Response(reserva_detalle(_mis_reservas(request).get(pk=reserva.pk)),
                        status=status.HTTP_201_CREATED)


@extend_schema(tags=["viajero"])
class MisReservasView(ListAPIView):
    permission_classes = [EsViajero]
    pagination_class = PaginacionTabla
    filter_backends = []

    def get_queryset(self):
        qs = _mis_reservas(self.request)
        estado = self.request.query_params.get("estado")
        hoy = timezone.localdate()
        if estado == "FINALIZADA":
            qs = qs.filter(estado="ACEPTADA", fecha_fin__lt=hoy)
        elif estado == "ACEPTADA":  # vigentes: las ya terminadas aparecen como finalizadas
            return qs.filter(estado="ACEPTADA", fecha_fin__gte=hoy).order_by("fecha_inicio")
        elif estado:
            qs = qs.filter(estado=estado)
        return qs.order_by("-creada_en")

    def list(self, request, *args, **kwargs):
        pagina = self.paginate_queryset(self.get_queryset())
        return self.get_paginated_response([reserva_resumen(r) for r in pagina])


@extend_schema(tags=["viajero"])
class ReservaDetalleView(APIView):
    permission_classes = [EsViajero]

    def get(self, request, pk):
        return Response(reserva_detalle(get_object_or_404(_mis_reservas(request), pk=pk)))


@extend_schema(tags=["viajero"])
class SimularCancelacionView(APIView):
    permission_classes = [EsViajero]

    def get(self, request, pk):
        reserva = get_object_or_404(_mis_reservas(request), pk=pk)
        return Response(solicitudes.simular_cancelacion(reserva))


@extend_schema(tags=["viajero"])
class CancelarView(APIView):
    permission_classes = [EsViajero]

    def post(self, request, pk):
        reserva = get_object_or_404(_mis_reservas(request), pk=pk)
        solicitudes.cancelar_por_viajero(reserva, request.data.get("motivo", ""))
        return Response(reserva_detalle(_mis_reservas(request).get(pk=pk)))


@extend_schema(tags=["viajero"], request=EvaluacionSerializer)
class EvaluarView(APIView):
    permission_classes = [EsViajero]

    def post(self, request, pk):
        reserva = get_object_or_404(_mis_reservas(request), pk=pk)
        ser = EvaluacionSerializer(data=request.data)
        ser.is_valid(raise_exception=True)
        evaluacion = solicitudes.crear_evaluacion(reserva, ser.validated_data)
        return Response({"id": evaluacion.id, "estado_moderacion": "PENDIENTE",
                         "mensaje": "Tu evaluación será revisada por BioTour antes de "
                                    "publicarse."}, status=status.HTTP_201_CREATED)


@extend_schema(tags=["viajero"])
class MisEvaluacionesView(APIView):
    permission_classes = [EsViajero]

    def get(self, request):
        from apps.calificaciones.models import Evaluacion

        return Response([{
            "id": e.id, "reserva": e.reserva.codigo,
            "emprendimiento": e.emprendimiento.nombre,
            "calificacion_general": e.calificacion_general, "comentario": e.comentario,
            "estado_moderacion": e.estado_moderacion,
            "estado_texto": e.get_estado_moderacion_display(),
            "motivo_moderacion": e.motivo_moderacion, "creada_en": e.creada_en,
        } for e in Evaluacion.objects.filter(viajero=request.user)
            .select_related("reserva", "emprendimiento")])
