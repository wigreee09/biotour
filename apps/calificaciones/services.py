"""Promedio, rangos y permanencia (sección 7.15 J y K; decisión D-17)."""
from decimal import ROUND_HALF_UP, Decimal

RANGOS = [  # (mínimo visible, etiqueta)
    (Decimal("4.5"), "Excelente"),
    (Decimal("4.0"), "Muy bueno"),
    (Decimal("3.0"), "Bueno"),
    (Decimal("2.0"), "Regular"),
    (Decimal("1.0"), "Deficiente"),
]
SIN_EVALUACIONES = "Nuevo en BioTour"
MINIMO_EVALUACIONES_SUSPENSION = 5


def promedio_visible(promedio_real):
    """Redondeo a 1 decimal, mitad hacia arriba (4,45 → 4,5)."""
    if promedio_real is None:
        return None
    return Decimal(str(promedio_real)).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)


def rango(promedio_real):
    """El rango usa el valor VISIBLE."""
    visible = promedio_visible(promedio_real)
    if visible is None:
        return SIN_EVALUACIONES
    for minimo, etiqueta in RANGOS:
        if visible >= minimo:
            return etiqueta
    return "Deficiente"


def estado_permanencia(promedio_real, cantidad):
    """La permanencia usa el promedio REAL, sin redondear (T&C prestadores 16.1)."""
    if not cantidad:
        return "NUEVO"
    real = Decimal(str(promedio_real))
    if real >= Decimal("4.5"):
        return "ACTIVO_DESTACADO"
    if real >= Decimal("4.0"):
        return "ACTIVO"
    if real >= Decimal("3.0"):
        return "EN_OBSERVACION"
    if cantidad >= MINIMO_EVALUACIONES_SUSPENSION:
        return "SUSPENDIDO"  # el admin debe CONFIRMAR la suspensión (D-11)
    return "EN_OBSERVACION"


def enviar_a_moderacion(evaluacion):
    """Envía la evaluación a las reseñas por revisar del Portal (la misma entrada que su API)."""
    from apps.calidad.resenas import recibir_resena
    from apps.catalogo.views import nombre_abreviado

    evaluacion.resena = recibir_resena(
        evaluacion.emprendimiento_id, evaluacion.reserva.codigo,
        nombre_abreviado(evaluacion.viajero.nombre), evaluacion.calificacion_general,
        evaluacion.comentario)
    evaluacion.save(update_fields=["resena"])


def aplicar_moderacion(resena):
    """BioTour publicó o rechazó la reseña: la evaluación queda igual y se avisa por la campana."""
    from apps.comun.notificaciones import notificar

    evaluacion = getattr(resena, "evaluacion", None)
    if evaluacion is None:  # reseña que llegó por la API, sin reserva en este sistema
        return
    evaluacion.estado_moderacion = resena.estado
    evaluacion.motivo_moderacion = resena.motivo_rechazo or ""
    evaluacion.moderada_por, evaluacion.moderada_en = resena.admin_moderador, resena.fecha_moderacion
    evaluacion.save(update_fields=["estado_moderacion", "motivo_moderacion", "moderada_por",
                                   "moderada_en"])
    nombre = resena.emprendimiento.nombre
    if resena.estado == "PUBLICADA":
        notificar("evaluacion_publicada", "Tu reseña fue publicada", nombre,
                  destinatario_id=evaluacion.viajero_id, enlace="/mis-resenas")
        notificar("evaluacion_publicada", "Tienes una nueva reseña",
                  f"{nombre}: {resena.calificacion} de 5.",
                  destinatario_id=resena.emprendimiento.emprendedor_id,
                  enlace="/emprendedor/evaluaciones")
    else:
        notificar("evaluacion_rechazada", "Tu reseña no fue publicada",
                  f"{nombre}: {resena.motivo_rechazo}", destinatario_id=evaluacion.viajero_id,
                  enlace="/mis-resenas")
