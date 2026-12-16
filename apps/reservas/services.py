"""Reglas de negocio de reservas (sección 7.15 B y G). Funciones puras y probadas.

Las vistas de las fases 6, 7 y 9 deben llamar a estas funciones: nunca se confía
en el total que envía el frontend (CP-10).
"""
from dataclasses import dataclass, field
from datetime import date, datetime, time, timedelta

from django.utils import timezone

POR_PERSONA_NOCHE = "POR_PERSONA_NOCHE"
POR_NOCHE = "POR_NOCHE"
POR_PERSONA = "POR_PERSONA"
POR_GRUPO = "POR_GRUPO"
POR_RESERVA = "POR_RESERVA"
POR_UNIDAD = "POR_UNIDAD"


def contar_noches(tipo_emprendimiento, fecha_inicio: date, fecha_fin: date) -> int:
    """ALOJAMIENTO: noches entre las fechas. EXPERIENCIA: siempre 1."""
    if tipo_emprendimiento == "EXPERIENCIA":
        return 1
    return (fecha_fin - fecha_inicio).days


def subtotal_modalidad(precio, tipo_precio, personas, noches) -> int:
    if tipo_precio == POR_PERSONA_NOCHE:
        return precio * personas * noches
    if tipo_precio == POR_NOCHE:
        return precio * noches
    if tipo_precio == POR_PERSONA:
        return precio * personas
    if tipo_precio == POR_GRUPO:
        return precio
    raise ValueError(f"tipo_precio desconocido: {tipo_precio}")


def subtotal_adicional(precio, tipo_cobro, personas, noches, cantidad=1) -> int:
    if tipo_cobro == POR_RESERVA:
        return precio
    if tipo_cobro == POR_PERSONA:
        return precio * personas
    if tipo_cobro == POR_NOCHE:
        return precio * noches
    if tipo_cobro == POR_PERSONA_NOCHE:
        return precio * personas * noches
    if tipo_cobro == POR_UNIDAD:
        return precio * cantidad
    raise ValueError(f"tipo_cobro desconocido: {tipo_cobro}")


@dataclass
class Cotizacion:
    noches: int
    subtotal_modalidad: int
    lineas_adicionales: list = field(default_factory=list)

    @property
    def total_adicionales(self):
        return sum(linea["subtotal"] for linea in self.lineas_adicionales)

    @property
    def total_estimado(self):
        return self.subtotal_modalidad + self.total_adicionales


def calcular_total(modalidad, fecha_inicio, fecha_fin, personas, adicionales=()):
    """adicionales: iterable de (ServicioAdicional, cantidad). Ya validados como
    activos y compatibles con la modalidad (la vista lo verifica, CP-09)."""
    noches = contar_noches(modalidad.emprendimiento.tipo, fecha_inicio, fecha_fin)
    cot = Cotizacion(noches, subtotal_modalidad(modalidad.precio, modalidad.tipo_precio,
                                                personas, noches))
    for adicional, cantidad in adicionales:
        cot.lineas_adicionales.append({
            "adicional": adicional,
            "cantidad": cantidad,
            "precio_unitario": adicional.precio,
            "tipo_cobro": adicional.tipo_cobro,
            "subtotal": subtotal_adicional(adicional.precio, adicional.tipo_cobro, personas,
                                           noches, cantidad),
        })
    return cot


# --- Política de cancelación (7.15 G) ----------------------------------------
# Tramos: (anticipación mínima en horas, porcentaje). Se evalúan de mayor a menor.
TRAMOS = {
    "FLEXIBLE": [(24, 100), (0, 0)],
    "MODERADA": [(5 * 24, 100), (24, 50), (0, 0)],
    "ESTRICTA": [(14 * 24, 100), (7 * 24, 50), (0, 0)],
}

HORA_INICIO_EXPERIENCIA_POR_DEFECTO = time(9, 0)  # decisión D-16


def inicio_programado(fecha_inicio: date, hora: time) -> datetime:
    return timezone.make_aware(datetime.combine(fecha_inicio, hora))


def porcentaje_devolucion(politica, inicio: datetime, momento: datetime) -> int:
    """Porcentaje informativo de devolución si se cancela en 'momento'."""
    horas = (inicio - momento) / timedelta(hours=1)
    if horas < 0:
        return 0
    for minimo, porcentaje in TRAMOS[politica]:
        if horas >= minimo:
            return porcentaje
    return 0


POLITICAS_DESCRIPCION = {
    "FLEXIBLE": {
        "nombre": "Flexible",
        "resumen": "Cancela hasta 24 horas antes y recibe el 100 % de devolución.",
        "tramos": [{"texto": "24 horas o más antes del inicio", "porcentaje": 100},
                   {"texto": "Menos de 24 horas antes", "porcentaje": 0}],
    },
    "MODERADA": {
        "nombre": "Moderada",
        "resumen": "100 % hasta 5 días antes; 50 % entre 5 días y 24 horas antes.",
        "tramos": [{"texto": "5 días o más antes del inicio", "porcentaje": 100},
                   {"texto": "Entre 5 días y 24 horas antes", "porcentaje": 50},
                   {"texto": "Menos de 24 horas antes", "porcentaje": 0}],
    },
    "ESTRICTA": {
        "nombre": "Estricta",
        "resumen": "100 % hasta 14 días antes; 50 % entre 14 y 7 días antes.",
        "tramos": [{"texto": "14 días o más antes del inicio", "porcentaje": 100},
                   {"texto": "Entre 14 y 7 días antes", "porcentaje": 50},
                   {"texto": "Menos de 7 días antes", "porcentaje": 0}],
    },
}
