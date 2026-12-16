"""API del EMPRENDEDOR (sección 9.4). Rol EMPRENDEDOR + propiedad: lo ajeno responde 404."""
from datetime import timedelta

from django.db.models import Prefetch, ProtectedError
from django.http import Http404
from django.shortcuts import get_object_or_404
from django.urls import reverse
from django.utils import timezone
from django.utils.dateparse import parse_date
from drf_spectacular.utils import extend_schema
from rest_framework import status
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.calificaciones.models import Evaluacion
from apps.catalogo.models import Emprendimiento, Modalidad, ServicioAdicional
from apps.comun.actividad import registrar
from apps.comun.excepciones import Conflicto
from apps.comun.notificaciones import notificar
from apps.comun.permisos import EsEmprendedor
from apps.integraciones.models import CalendarioIcs, nuevo_token
from apps.membresias.servicios import ESTADOS_PAGABLES, sumar_un_mes
from apps.reservas import prestador
from apps.reservas.models import Reserva

from . import calendario, cambios, planes
from .serializers import (MENSAJE_INFORMAL, AdicionalSerializer, EdicionDirectaSerializer,
                          EmprendimientoPrestadorSerializer, ModalidadSerializer)

HORAS_ALERTA = 48


class _Base(APIView):
    permission_classes = [EsEmprendedor]

    def mis_emprendimientos(self):
        return (Emprendimiento.objects.filter(emprendedor=self.request.user)
                .select_related("comuna", "formal__politica"))

    def emprendimiento(self, pk):
        return get_object_or_404(self.mis_emprendimientos(), pk=pk)

    def emprendimiento_formal(self, pk):
        """Solo los formales pueden ofrecer modalidades y adicionales (Ley 21.713)."""
        emp = self.emprendimiento(pk)
        if not emp.es_formal:
            raise Conflicto(MENSAJE_INFORMAL)
        return emp

    def modalidad(self, pk):
        return get_object_or_404(Modalidad.objects.select_related("emprendimiento"), pk=pk,
                                 emprendimiento__emprendedor=self.request.user)

    def mis_reservas(self):
        return (Reserva.objects.filter(modalidad__emprendimiento__emprendedor=self.request.user)
                .select_related("modalidad__emprendimiento", "viajero")
                .prefetch_related("adicionales__adicional"))


def _accion(funcion, *args):
    try:
        return funcion(*args)
    except Reserva.DoesNotExist:
        raise Http404
    except ValueError as exc:
        raise ValidationError({str(exc): ["Este campo es obligatorio."]})


def solicitud_json(r):
    ahora = timezone.now()
    horas = (ahora - r.creada_en) / timedelta(hours=1)
    finalizada = r.finalizada
    return {
        "id": r.id, "codigo": r.codigo,
        # El correo del viajero solo se revela con la reserva aceptada (divulgación progresiva).
        "viajero": {"nombre": r.viajero.nombre,
                    "correo": r.viajero.email if r.estado == "ACEPTADA" else None},
        "emprendimiento": {"id": r.modalidad.emprendimiento_id,
                           "nombre": r.modalidad.emprendimiento.nombre,
                           "tipo": r.modalidad.emprendimiento.tipo},
        "modalidad": {"id": r.modalidad_id, "nombre": r.modalidad.nombre},
        "fecha_inicio": r.fecha_inicio, "fecha_fin": r.fecha_fin,
        "cantidad_personas": r.cantidad_personas,
        "precio_unitario": r.precio_unitario, "tipo_precio": r.get_tipo_precio_display(),
        "subtotal_modalidad": r.subtotal_modalidad,
        "adicionales": [{"nombre": a.adicional.nombre, "cantidad": a.cantidad,
                         "subtotal": a.subtotal} for a in r.adicionales.all()],
        "total_estimado": r.total_estimado, "mensaje_viajero": r.mensaje_viajero,
        "politica_cancelacion": r.get_politica_cancelacion_display(),
        "estado": "FINALIZADA" if finalizada else r.estado,
        "estado_texto": "Finalizada" if finalizada else r.get_estado_display(),
        "motivo_rechazo": r.motivo_rechazo, "motivo_cancelacion": r.motivo_cancelacion,
        "porcentaje_devolucion": r.porcentaje_devolucion,
        # Monto estimado a devolver: % de la política sobre el total de la reserva.
        "monto_devolucion": (round(r.total_estimado * r.porcentaje_devolucion / 100)
                             if r.porcentaje_devolucion is not None else None),
        "cancelada_en": r.cancelada_en,
        "estado_reembolso": r.estado_reembolso,
        "estado_reembolso_texto": r.get_estado_reembolso_display(),
        "pago_recibido": r.pago_recibido, "creada_en": r.creada_en,
        "horas_sin_respuesta": int(horas) if r.estado == "PENDIENTE" else None,
        "atrasada": r.estado == "PENDIENTE" and horas > HORAS_ALERTA,
        "puede_cancelar": r.estado == "ACEPTADA" and r.fecha_inicio >= timezone.localdate(),
    }


@extend_schema(tags=["emprendedor"])
class ResumenView(_Base):
    def get(self, request):
        reservas = self.mis_reservas()
        hoy = timezone.localdate()
        pendientes = reservas.filter(estado="PENDIENTE")
        limite = timezone.now() - timedelta(hours=HORAS_ALERTA)
        suscripcion = planes.suscripcion_de(request.user)
        return Response({
            "pendientes": pendientes.count(),
            "pendientes_atrasadas": pendientes.filter(creada_en__lt=limite).count(),
            "proximas": [solicitud_json(r) for r in reservas.filter(
                estado="ACEPTADA", fecha_fin__gte=hoy).order_by("fecha_inicio")[:5]],
            "reembolsos_pendientes": reservas.filter(estado_reembolso="PENDIENTE").count(),
            "cambios_pendientes": cambios.pendientes(request.user),
            "emprendimientos": [{
                "id": e.id, "nombre": e.nombre, "estado": e.estado,
                "estado_nombre": e.get_estado_display(),
                "permanencia": e.get_estado_permanencia_display(),
                "calificacion": EmprendimientoPrestadorSerializer().get_calificacion(e),
            } for e in self.mis_emprendimientos()],
            "suscripcion": ({"plan": suscripcion.plan.nombre, "estado": suscripcion.estado,
                             "estado_nombre": suscripcion.get_estado_display(),
                             "proximo_vencimiento": planes.vence(suscripcion)}
                            if suscripcion else None),
        })


# --- Solicitudes y reservas ---------------------------------------------------
@extend_schema(tags=["emprendedor"])
class SolicitudesView(_Base):
    def get(self, request):
        qs = self.mis_reservas()
        p = request.query_params
        vista = p.get("vista", "pendientes")
        hoy = timezone.localdate()
        if vista == "pendientes":
            qs = qs.filter(estado="PENDIENTE").order_by("creada_en")
        elif vista == "proximas":
            qs = qs.filter(estado="ACEPTADA", fecha_fin__gte=hoy).order_by("fecha_inicio")
        elif vista == "reembolsos":
            qs = qs.filter(estado_reembolso="PENDIENTE").order_by("cancelada_en")
        else:
            qs = qs.order_by("-creada_en")
        if p.get("modalidad_id"):
            qs = qs.filter(modalidad_id=p["modalidad_id"])
        if p.get("emprendimiento_id"):
            qs = qs.filter(modalidad__emprendimiento_id=p["emprendimiento_id"])
        return Response([solicitud_json(r) for r in qs[:200]])


@extend_schema(tags=["emprendedor"])
class SolicitudDetalleView(_Base):
    def get(self, request, pk):
        return Response(solicitud_json(get_object_or_404(self.mis_reservas(), pk=pk)))


class _AccionReserva(_Base):
    funcion = None

    def post(self, request, pk):
        resultado = _accion(self.ejecutar, pk, request)
        r = resultado[0] if isinstance(resultado, tuple) else resultado
        datos = solicitud_json(self.mis_reservas().get(pk=r.pk))
        if isinstance(resultado, tuple):
            datos["rechazadas_automaticamente"] = resultado[1]
        return Response(datos)


@extend_schema(tags=["emprendedor"])
class AceptarView(_AccionReserva):
    def ejecutar(self, pk, request):
        return prestador.aceptar(pk, request.user)


@extend_schema(tags=["emprendedor"])
class RechazarView(_AccionReserva):
    def ejecutar(self, pk, request):
        return prestador.rechazar(pk, request.user, request.data.get("motivo", ""))


@extend_schema(tags=["emprendedor"])
class CancelarReservaView(_AccionReserva):
    def ejecutar(self, pk, request):
        return prestador.cancelar_por_prestador(pk, request.user, request.data.get("motivo", ""))


@extend_schema(tags=["emprendedor"])
class PagoRecibidoView(_AccionReserva):
    def ejecutar(self, pk, request):
        return prestador.marcar_pago_recibido(pk, request.user)


@extend_schema(tags=["emprendedor"])
class ReembolsoRealizadoView(_AccionReserva):
    def ejecutar(self, pk, request):
        return prestador.marcar_reembolso_realizado(pk, request.user)


# --- Emprendimiento -------------------------------------------------------------
def _con_relaciones(qs):
    return qs.prefetch_related(
        "actividades", "medios__emprendimiento",
        Prefetch("modalidades", queryset=Modalidad.objects.prefetch_related("fotos")),
        Prefetch("adicionales", queryset=ServicioAdicional.objects.prefetch_related("modalidades")))


@extend_schema(tags=["emprendedor"])
class EmprendimientosView(_Base):
    def get(self, request):
        return Response(EmprendimientoPrestadorSerializer(
            _con_relaciones(self.mis_emprendimientos()), many=True).data)


@extend_schema(tags=["emprendedor"])
class EmprendimientoView(_Base):
    def get(self, request, pk):
        emp = get_object_or_404(_con_relaciones(self.mis_emprendimientos()), pk=pk)
        return Response(EmprendimientoPrestadorSerializer(emp).data)

    @extend_schema(request=EdicionDirectaSerializer)
    def patch(self, request, pk):
        emp = self.emprendimiento(pk)
        prohibidos = set(request.data) - set(EdicionDirectaSerializer.Meta.fields)
        if prohibidos:  # CP-12
            return Response({"error": "Estos datos deben proponerse como cambio a BioTour.",
                             "detalle": {c: ["Debe proponerse como cambio."] for c in prohibidos}},
                            status=400)
        politica_antes = emp.politica_cancelacion
        ser = EdicionDirectaSerializer(emp, data=request.data, partial=True)
        ser.is_valid(raise_exception=True)
        ser.save()
        if emp.politica_cancelacion != politica_antes:
            registrar(request.user, "politica.cambiada", "emprendimiento", emp.id,
                      {"antes": politica_antes, "despues": emp.politica_cancelacion})
        registrar(request.user, "emprendimiento.editado", "emprendimiento", emp.id,
                  {"campos": sorted(request.data)})
        return self.get(request, pk)


# --- Modalidades y adicionales ------------------------------------------------
@extend_schema(tags=["emprendedor"], request=ModalidadSerializer)
class ModalidadesView(_Base):
    def get(self, request, pk):
        emp = self.emprendimiento(pk)
        return Response(ModalidadSerializer(emp.modalidades.prefetch_related("fotos"),
                                            many=True).data)

    def post(self, request, pk):
        emp = self.emprendimiento_formal(pk)
        ser = ModalidadSerializer(data=request.data)
        ser.is_valid(raise_exception=True)
        m = ser.save(emprendimiento=emp)
        registrar(request.user, "modalidad.creada", "modalidad", m.id)
        return Response(ModalidadSerializer(m).data, status=status.HTTP_201_CREATED)


@extend_schema(tags=["emprendedor"], request=ModalidadSerializer)
class ModalidadView(_Base):
    def _obtener(self, pk, mid):
        return get_object_or_404(Modalidad, pk=mid, emprendimiento=self.emprendimiento(pk))

    def patch(self, request, pk, mid):
        m = self._obtener(pk, mid)
        ser = ModalidadSerializer(m, data=request.data, partial=True)
        ser.is_valid(raise_exception=True)
        ser.save()
        registrar(request.user, "modalidad.editada", "modalidad", m.id)
        return Response(ModalidadSerializer(m).data)

    def delete(self, request, pk, mid):
        m = self._obtener(pk, mid)
        if m.reservas.exists():
            raise Conflicto("Esta modalidad tiene reservas: no se puede eliminar, solo "
                            "desactivar.")
        try:
            m.delete()
        except ProtectedError:
            raise Conflicto("Esta modalidad tiene reservas: solo se puede desactivar.")
        return Response(status=204)


@extend_schema(tags=["emprendedor"], request=AdicionalSerializer)
class AdicionalesView(_Base):
    def get(self, request, pk):
        emp = self.emprendimiento(pk)
        return Response(AdicionalSerializer(emp.adicionales.prefetch_related("modalidades"),
                                            many=True).data)

    def post(self, request, pk):
        emp = self.emprendimiento_formal(pk)
        ser = AdicionalSerializer(data=request.data, context={"emprendimiento": emp})
        ser.is_valid(raise_exception=True)
        a = ser.save(emprendimiento=emp)
        registrar(request.user, "adicional.creado", "servicio_adicional", a.id)
        return Response(AdicionalSerializer(a).data, status=status.HTTP_201_CREATED)


@extend_schema(tags=["emprendedor"], request=AdicionalSerializer)
class AdicionalView(_Base):
    def _obtener(self, pk, aid):
        emp = self.emprendimiento(pk)
        return emp, get_object_or_404(ServicioAdicional, pk=aid, emprendimiento=emp)

    def patch(self, request, pk, aid):
        emp, a = self._obtener(pk, aid)
        ser = AdicionalSerializer(a, data=request.data, partial=True,
                                  context={"emprendimiento": emp})
        ser.is_valid(raise_exception=True)
        ser.save()
        return Response(AdicionalSerializer(a).data)

    def delete(self, request, pk, aid):
        _, a = self._obtener(pk, aid)
        if a.reservas.exists():
            raise Conflicto("Este servicio ya fue reservado: no se puede eliminar, solo "
                            "desactivar.")
        a.delete()
        return Response(status=204)


# --- Calendario -----------------------------------------------------------------
def _fechas(request):
    fechas = [parse_date(str(f)) for f in request.data.get("fechas", [])]
    if not fechas or None in fechas:
        raise ValidationError({"fechas": ["Envía una lista de fechas AAAA-MM-DD."]})
    return fechas


@extend_schema(tags=["emprendedor"])
class CalendarioView(_Base):
    def get(self, request, mid):
        m = self.modalidad(mid)
        texto = request.query_params.get("mes") or timezone.localdate().strftime("%Y-%m")
        try:
            anio, numero = (int(x) for x in texto.split("-"))
            return Response(calendario.mes(m, anio, numero))
        except ValueError:
            raise ValidationError({"mes": ["Usa el formato AAAA-MM."]})


@extend_schema(tags=["emprendedor"])
class BloquearView(_Base):
    def post(self, request, mid):
        try:
            return Response(calendario.bloquear(self.modalidad(mid), _fechas(request),
                                                request.user))
        except ValueError as exc:
            raise ValidationError({"fechas": [str(exc)]})


@extend_schema(tags=["emprendedor"])
class HabilitarView(_Base):
    def post(self, request, mid):
        try:
            return Response(calendario.habilitar(self.modalidad(mid), _fechas(request),
                                                 request.user))
        except ValueError as exc:
            raise ValidationError({"fechas": [str(exc)]})


def _ics_json(request, cal):
    return {"url": request.build_absolute_uri(reverse("calendario_ics", args=[cal.token])),
            "creado_en": cal.creado_en, "regenerado_en": cal.regenerado_en}


@extend_schema(tags=["emprendedor"])
class CalendarioIcsView(_Base):
    def get(self, request, pk):
        cal, _ = CalendarioIcs.objects.get_or_create(emprendimiento=self.emprendimiento(pk))
        return Response(_ics_json(request, cal))


@extend_schema(tags=["emprendedor"])
class RegenerarIcsView(_Base):
    def post(self, request, pk):
        cal, _ = CalendarioIcs.objects.get_or_create(emprendimiento=self.emprendimiento(pk))
        cal.token, cal.regenerado_en = nuevo_token(), timezone.now()
        cal.save()
        registrar(request.user, "calendario.ics_regenerado", "emprendimiento", pk)
        return Response(_ics_json(request, cal))


# --- Propuestas de cambio --------------------------------------------------------
def _cambio(funcion, *args):
    try:
        return Response({"id": funcion(*args), "estado": "pendiente",
                         "mensaje": "Tu propuesta quedó pendiente de aprobación de BioTour."},
                        status=201)
    except cambios.ErrorCambio as exc:
        raise ValidationError(exc.errores)


@extend_schema(tags=["emprendedor"])
class CambiosView(_Base):
    def get(self, request):
        return Response(cambios.listar(request.user))

    def post(self, request):
        emp = self.emprendimiento(request.data.get("emprendimiento_id") or 0)
        return _cambio(cambios.proponer, request.user, emp, request.data.get("tipo"),
                       request.data.get("datos_nuevos"), request.data.get("comentario", ""))


@extend_schema(tags=["emprendedor"])
class CambioFotoView(_Base):
    def post(self, request):
        emp = self.emprendimiento(request.data.get("emprendimiento_id") or 0)
        if request.data.get("eliminar_foto_id"):
            return _cambio(cambios.proponer_eliminar_foto, request.user, emp,
                           int(request.data["eliminar_foto_id"]))
        return _cambio(cambios.proponer_foto, request.user, emp, request.FILES.get("imagen"),
                       request.data.get("texto_alternativo", ""),
                       request.data.get("modalidad_id") or None)


# --- Evaluaciones ------------------------------------------------------------------
@extend_schema(tags=["emprendedor"])
class EvaluacionesView(_Base):
    def get(self, request):
        qs = (Evaluacion.objects.filter(emprendimiento__emprendedor=request.user,
                                        estado_moderacion="PUBLICADA")
              .select_related("reserva__modalidad", "viajero", "emprendimiento"))
        from apps.catalogo.views import nombre_abreviado

        return Response([{
            "id": e.id, "emprendimiento_id": e.emprendimiento_id,
            "emprendimiento": e.emprendimiento.nombre,
            "reserva": e.reserva.codigo, "modalidad": e.reserva.modalidad.nombre,
            "viajero": nombre_abreviado(e.viajero.nombre),
            "calificacion_general": e.calificacion_general,
            "criterios": {c: getattr(e, c) for c in ("atencion", "limpieza", "cumplimiento",
                                                     "calidad_seguridad", "precio_calidad")},
            "comentario": e.comentario, "creada_en": e.creada_en,
            "respuesta_prestador": e.respuesta_prestador, "respuesta_estado": e.respuesta_estado,
            "revision_solicitada": e.revision_solicitada, "motivo_revision": e.motivo_revision,
        } for e in qs])


class _EvaluacionPropia(_Base):
    def evaluacion(self, pk):
        return get_object_or_404(Evaluacion, pk=pk, emprendimiento__emprendedor=self.request.user,
                                 estado_moderacion="PUBLICADA")


@extend_schema(tags=["emprendedor"])
class ResponderEvaluacionView(_EvaluacionPropia):
    def post(self, request, pk):
        e = self.evaluacion(pk)
        texto = (request.data.get("respuesta") or "").strip()
        if not texto:
            raise ValidationError({"respuesta": ["Escribe tu respuesta."]})
        if len(texto) > 2000:
            raise ValidationError({"respuesta": ["Máximo 2000 caracteres."]})
        e.respuesta_prestador, e.respuesta_estado = texto, "PENDIENTE"
        e.respuesta_en = timezone.now()
        e.save(update_fields=["respuesta_prestador", "respuesta_estado", "respuesta_en"])
        notificar("evaluacion_por_moderar", "Respuesta de prestador por moderar",
                  f"{e.emprendimiento.nombre} respondió una reseña.", destinatario_rol="ADMIN",
                  enlace="/panel/cambios/", datos={"evaluacion_id": e.id})
        return Response({"mensaje": "Tu respuesta será revisada por BioTour antes de publicarse.",
                         "respuesta_estado": "PENDIENTE"})


@extend_schema(tags=["emprendedor"])
class SolicitarRevisionView(_EvaluacionPropia):
    def post(self, request, pk):
        e = self.evaluacion(pk)
        motivo = (request.data.get("motivo") or "").strip()
        if not motivo:
            raise ValidationError({"motivo": ["Explica por qué pides la revisión."]})
        if e.revision_solicitada and not e.revision_resuelta_en:
            raise Conflicto("Ya pediste la revisión de esta evaluación.")
        e.revision_solicitada, e.motivo_revision, e.revision_resuelta_en = True, motivo, None
        e.save(update_fields=["revision_solicitada", "motivo_revision", "revision_resuelta_en"])
        notificar("revision_solicitada", "Solicitud de revisión de evaluación",
                  f"{e.emprendimiento.nombre} pide revisar una reseña publicada.",
                  destinatario_rol="ADMIN", enlace="/panel/cambios/",
                  datos={"evaluacion_id": e.id})
        return Response({"mensaje": "BioTour revisará la evaluación."})


# --- Plan ----------------------------------------------------------------------------
def _suscripcion_json(s):
    if not s:
        return None
    return {
        "plan": planes.plan_json(s.plan, s.plan_id),
        "precio_acordado": s.monto_mensual, "estado": s.estado,
        "estado_nombre": s.get_estado_display(),
        "fecha_activacion": s.fecha_activacion or s.fecha_inicio_prueba,
        "proximo_vencimiento": planes.vence(s),
        "renovacion_automatica": s.renovacion_automatica,
        "puede_pagar": s.estado in ESTADOS_PAGABLES and bool(s.monto_mensual),
        "pagos": [{"periodo_desde": p.periodo, "periodo_hasta": sumar_un_mes(p.periodo),
                   "monto": p.monto, "fecha_pago": timezone.localdate(p.fecha_pago),
                   "medio": p.pasarela.replace("_", " ").title()}
                  for p in s.pagos.filter(estado="APROBADO")],
    }


@extend_schema(tags=["emprendedor"])
class SuscripcionView(_Base):
    def get(self, request):
        return Response(_suscripcion_json(planes.suscripcion_de(request.user)))


@extend_schema(tags=["emprendedor"])
class PlanesView(_Base):
    """Planes disponibles, el actual y la solicitud de cambio pendiente."""

    def get(self, request):
        return Response(planes.listar(request.user))


@extend_schema(tags=["emprendedor"])
class CambiarPlanView(_Base):
    def post(self, request):
        try:
            pendiente = planes.solicitar_cambio(request.user, request.data.get("plan_id"),
                                                request.data.get("comentario", ""))
        except cambios.ErrorCambio as exc:
            raise ValidationError(exc.errores)
        return Response({"solicitud_pendiente": pendiente,
                         "mensaje": "Solicitud enviada. BioTour te contactará para confirmar el "
                                    "cambio y el pago."}, status=201)

    def delete(self, request):
        if not planes.cancelar_solicitud(request.user):
            raise Http404
        return Response(status=204)


def _cambiar_renovacion(request, renovar):
    s = planes.suscripcion_de(request.user)
    if not s:
        raise Http404
    s.renovacion_automatica = renovar
    s.cancelacion_solicitada_en = None if renovar else timezone.now()
    s.save(update_fields=["renovacion_automatica", "cancelacion_solicitada_en"])
    registrar(request.user, "suscripcion.renovar" if renovar else "suscripcion.no_renovar",
              "suscripcion", s.id)
    notificar("suscripcion_suspendida" if not renovar else "cambio_propuesto",
              "Prestador no renovará su plan" if not renovar else "Prestador retoma su renovación",
              f"{request.user.nombre} {'pidió no renovar' if not renovar else 'volverá a renovar'} "
              f"su plan {s.plan.nombre}.", destinatario_rol="ADMIN",
              enlace="/panel/emprendimientos/")
    return Response(_suscripcion_json(s))


@extend_schema(tags=["emprendedor"])
class NoRenovarView(_Base):
    def post(self, request):
        return _cambiar_renovacion(request, False)


@extend_schema(tags=["emprendedor"])
class RenovarView(_Base):
    def post(self, request):
        return _cambiar_renovacion(request, True)
