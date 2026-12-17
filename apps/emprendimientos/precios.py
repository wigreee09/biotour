"""Precio de referencia y filtro por presupuesto del Portal (RF-01 y RF-12).

El precio «desde» es Emprendimiento.precio_desde: se calcula con las modalidades que el emprendedor publica en su
Espacio Emprendedor. Un emprendimiento sin precio (informal, o formal que aún no carga modalidades) no se descarta
por presupuesto: se muestra como «Precio por confirmar».
"""
from django.utils.translation import gettext_lazy as _

from apps.calificaciones.services import rango

PRESUPUESTOS = [
    (30000, _('Hasta $30.000')),
    (50000, _('Hasta $50.000')),
    (80000, _('Hasta $80.000')),
    (120000, _('Hasta $120.000')),
]


def filtrar_presupuesto(consulta, maximo):
    """Quita los emprendimientos cuyo precio desde supera el presupuesto."""
    return consulta.exclude(precio_desde__gt=maximo) if maximo else consulta


def precio_referencia(emprendimiento):
    """(monto, unidad) del precio desde, o (None, '') si no hay. Los informales no publican precios (Ley 21.713)."""
    monto = emprendimiento.precio_desde
    if not emprendimiento.es_formal or not monto:
        return None, ''
    modalidad = emprendimiento.modalidades.filter(activo=True, precio=monto).first()
    return monto, modalidad.get_tipo_precio_display() if modalidad else ''


def con_precio_y_rango(emprendimientos):
    """Agrega precio, unidad y rango de calificación a cada emprendimiento, para las tarjetas."""
    lista = list(emprendimientos)
    for e in lista:
        e.precio, e.unidad_precio = precio_referencia(e)
        e.rango = rango(e.calificacion_promedio) if e.calificacion_promedio is not None else ''
    return lista
