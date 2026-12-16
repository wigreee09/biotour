"""Planes y solicitud de cambio de plan del emprendedor (secciones 1.2, 7.12, 7.13).

El emprendedor SOLICITA el cambio y BioTour lo aplica desde su panel. La solicitud es una fila de
`solicitud_cambio` (CAMBIO_PLAN). Plan y Suscripcion son las tablas únicas del Portal (una por emprendimiento).
"""
from django.conf import settings

from apps.afiliacion.models import Plan
from apps.comun.actividad import registrar
from apps.membresias.models import Suscripcion

from .cambios import ErrorCambio, crear
from .models import SolicitudCambio

PENDIENTE = {"tipo": SolicitudCambio.Tipo.CAMBIO_PLAN, "estado": SolicitudCambio.Estado.PENDIENTE}


def beneficios(plan):
    """"Título: detalle" por línea → [{"titulo", "detalle"}]."""
    lista = []
    for linea in (plan.beneficios or "").splitlines():
        if not linea.strip():
            continue
        titulo, _, detalle = linea.partition(":")
        detalle = detalle.strip()
        lista.append({"titulo": titulo.strip(), "detalle": detalle[:1].upper() + detalle[1:]})
    return lista


def plan_json(plan, actual_id=None):
    return {"id": plan.id, "numero": plan.orden, "nombre": plan.nombre,
            "descripcion": plan.descripcion, "beneficios": beneficios(plan),
            "precio_mensual": plan.precio_mensual, "a_convenir": plan.precio_mensual is None,
            "es_actual": plan.id == actual_id}


def suscripcion_de(usuario):
    return (Suscripcion.objects.filter(emprendimiento__emprendedor=usuario).exclude(estado="CANCELADA")
            .select_related("plan").order_by("pk").first())


def vence(suscripcion):
    """Próximo vencimiento; durante la prueba gratis, el día en que termina."""
    return suscripcion.proximo_vencimiento or suscripcion.fecha_fin_prueba


def solicitud_pendiente(usuario):
    s = SolicitudCambio.objects.filter(emprendedor=usuario, **PENDIENTE).first()
    if not s:
        return None
    return {"id": s.id, "plan_id": s.datos_nuevos["plan_id"], "plan": s.datos_nuevos["plan"],
            "creado_en": s.creado_en, "comentario": s.comentario_emprendedor}


def listar(usuario):
    s = suscripcion_de(usuario)
    return {
        "planes": [plan_json(p, s.plan_id if s else None)
                   for p in Plan.objects.filter(activo=True).order_by("orden")],
        "solicitud_pendiente": solicitud_pendiente(usuario),
        "whatsapp": settings.BIOTOUR_WHATSAPP or None,
    }


def solicitar_cambio(usuario, plan_id, comentario=""):
    try:
        plan = Plan.objects.get(pk=plan_id, activo=True)
    except (Plan.DoesNotExist, ValueError, TypeError):
        raise ErrorCambio({"plan_id": ["Elige un plan disponible."]})
    s = suscripcion_de(usuario)
    if s and s.plan_id == plan.id:
        raise ErrorCambio({"plan_id": ["Ya tienes este plan."]})
    # Una sola solicitud de plan pendiente: la nueva reemplaza a la anterior.
    SolicitudCambio.objects.filter(emprendedor=usuario, **PENDIENTE).delete()
    crear(usuario, usuario.emprendimientos.order_by("pk").first(),
          SolicitudCambio.Tipo.CAMBIO_PLAN,
          {"plan_id": plan.id, "plan": plan.nombre, "precio_mensual": plan.precio_mensual},
          ({"plan_id": s.plan_id, "plan": s.plan.nombre, "precio_acordado": s.monto_mensual}
           if s else None), comentario)
    return solicitud_pendiente(usuario)


def cancelar_solicitud(usuario):
    borradas, _ = SolicitudCambio.objects.filter(emprendedor=usuario, **PENDIENTE).delete()
    if borradas:
        registrar(usuario, "suscripcion.cambio_plan_cancelado", "suscripcion", None)
    return borradas
