"""Filtros del catálogo (sección 9.2). Los de precio, personas y fechas se aplican sobre
UNA MISMA modalidad activa: el emprendimiento aparece si al menos una cumple todo (CP-11)."""
from datetime import timedelta

from django.db.models import Exists, OuterRef, Q
from django.utils.dateparse import parse_date

from .models import Disponibilidad, Modalidad

ORDENES = {"precio": "precio_desde", "-precio": "-precio_desde",
           "calificacion": "-calificacion_promedio", "recientes": "-creado_en"}


def _entero(valor):
    try:
        return int(valor)
    except (TypeError, ValueError):
        return None


def filtrar(qs, p):
    if p.get("q"):
        qs = qs.filter(Q(nombre__icontains=p["q"]) | Q(descripcion__icontains=p["q"])
                       | Q(sector__icontains=p["q"]))
    for campo, columna in (("comuna", "comuna__codigo"), ("categoria", "subtipo"), ("tipo", "tipo")):
        if p.get(campo):
            qs = qs.filter(**{columna: p[campo]})
    if p.get("politica"):
        politica = Q(formal__politica__nombre__iexact=p["politica"])
        if p["politica"] == "MODERADA":  # la que rige si el prestador aún no eligió
            politica |= Q(formal__politica__isnull=True)
        qs = qs.filter(politica)
    if p.get("actividad") and _entero(p["actividad"]):
        qs = qs.filter(actividades__id=_entero(p["actividad"]))
    if p.get("accesible") in ("1", "true"):
        qs = qs.filter(accesible=True)
    if p.get("calificacion_min"):
        try:
            qs = qs.filter(calificacion_promedio__gte=float(p["calificacion_min"]))
        except ValueError:
            pass

    mods = Modalidad.objects.filter(emprendimiento=OuterRef("pk"), activo=True)
    usar = False
    if _entero(p.get("precio_min")) is not None:
        mods, usar = mods.filter(precio__gte=_entero(p["precio_min"])), True
    if _entero(p.get("precio_max")) is not None:
        mods, usar = mods.filter(precio__lte=_entero(p["precio_max"])), True
    personas = _entero(p.get("personas"))
    if personas:
        mods = mods.filter(capacidad_maxima__gte=personas, capacidad_minima__lte=personas)
        usar = True
    inicio, fin = parse_date(p.get("fecha_inicio") or ""), parse_date(p.get("fecha_fin") or "")
    if inicio:
        ultimo = max((fin or inicio) - timedelta(days=1), inicio)
        ocupado = Disponibilidad.objects.filter(modalidad=OuterRef("pk"), fecha__gte=inicio,
                                                fecha__lte=ultimo)
        mods, usar = mods.filter(~Exists(ocupado)), True
    if usar:
        qs = qs.filter(Exists(mods))

    return qs.order_by(ORDENES.get(p.get("orden"), "-calificacion_promedio"), "nombre").distinct()
