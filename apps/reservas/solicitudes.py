"""Operaciones de reserva del VIAJERO (sección 7.15 A, C, F e I).

Las vistas validan permisos y llaman a estas funciones; aquí vive la regla de negocio.
"""
from datetime import timedelta

from django.db import transaction
from django.utils import timezone

from apps.catalogo.models import Disponibilidad, Modalidad, ServicioAdicional, q_reservable
from apps.comun.actividad import registrar
from apps.comun.excepciones import Conflicto
from apps.comun.notificaciones import notificar

from .models import Reserva, ReservaAdicional
from .services import (HORA_INICIO_EXPERIENCIA_POR_DEFECTO, calcular_total, inicio_programado,
                       porcentaje_devolucion)

MAX_NOCHES = 30
MAX_DIAS_ADELANTE = 365
DIAS_PARA_EVALUAR = 30


class ErrorValidacion(Exception):
    """Errores por campo → 400 (CP-09)."""

    def __init__(self, errores):
        super().__init__(str(errores))
        self.errores = errores


def dias_ocupados(tipo, inicio, fin):
    """Días que ocupa la reserva: noches de alojamiento o el único día de la experiencia."""
    if tipo == "EXPERIENCIA":
        return [inicio]
    return [inicio + timedelta(days=i) for i in range((fin - inicio).days)]


def parsear_adicionales(texto):
    """'3:1,5:2' → [(3, 1), (5, 2)]."""
    pares = []
    for parte in (texto or "").split(","):
        if not parte.strip():
            continue
        id_, _, cant = parte.partition(":")
        try:
            pares.append((int(id_), int(cant or 1)))
        except ValueError:
            raise ErrorValidacion({"adicionales": ["Formato de adicionales no válido."]})
    return pares


def validar(modalidad, inicio, fin, personas, adicionales_pedidos):
    """Devuelve (fin_normalizado, [(adicional, cantidad)]) o lanza ErrorValidacion."""
    emp = modalidad.emprendimiento
    errores = {}
    hoy = timezone.localdate()
    if emp.tipo == "EXPERIENCIA":
        fin = inicio
    if inicio < hoy:
        errores["fecha_inicio"] = ["La fecha de inicio no puede estar en el pasado."]
    elif inicio > hoy + timedelta(days=MAX_DIAS_ADELANTE):
        errores["fecha_inicio"] = ["Solo se puede reservar hasta 12 meses hacia adelante."]
    if emp.tipo == "ALOJAMIENTO":
        if fin is None or fin <= inicio:
            errores["fecha_fin"] = ["La fecha de salida debe ser posterior a la de llegada."]
        elif (fin - inicio).days > MAX_NOCHES:
            errores["fecha_fin"] = [f"El máximo es de {MAX_NOCHES} noches."]
    if personas is None or not (modalidad.capacidad_minima <= personas
                                <= modalidad.capacidad_maxima):
        errores["cantidad_personas"] = [
            f"Esta modalidad admite entre {modalidad.capacidad_minima} y "
            f"{modalidad.capacidad_maxima} personas."]

    elegidos = []
    vistos = set()
    compatibles = {a.id: a for a in ServicioAdicional.objects.filter(
        emprendimiento=emp, activo=True, modalidades=modalidad)}
    for adicional_id, cantidad in adicionales_pedidos:
        adicional = compatibles.get(adicional_id)
        if adicional is None or adicional_id in vistos:
            errores.setdefault("adicionales", []).append(
                "Uno de los servicios adicionales no está disponible para esta modalidad.")
            continue
        vistos.add(adicional_id)
        if adicional.tipo_cobro == "POR_UNIDAD":
            maximo = adicional.cantidad_maxima or 99
            if not 1 <= cantidad <= maximo:
                errores.setdefault("adicionales", []).append(
                    f"{adicional.nombre}: la cantidad debe estar entre 1 y {maximo}.")
                continue
        else:
            cantidad = 1
        elegidos.append((adicional, cantidad))
    if errores:
        raise ErrorValidacion(errores)
    return fin, elegidos


def dias_libres(modalidad, dias):
    return not Disponibilidad.objects.filter(modalidad=modalidad, fecha__in=dias).exists()


def cotizar(modalidad, inicio, fin, personas, adicionales_pedidos):
    fin, elegidos = validar(modalidad, inicio, fin, personas, adicionales_pedidos)
    cot = calcular_total(modalidad, inicio, fin, personas, elegidos)
    dias = dias_ocupados(modalidad.emprendimiento.tipo, inicio, fin)
    return fin, elegidos, cot, dias_libres(modalidad, dias)


def crear_solicitud(viajero, modalidad_id, inicio, fin, personas, adicionales_pedidos,
                    mensaje=""):
    with transaction.atomic():
        try:
            modalidad = (Modalidad.objects.select_for_update().select_related("emprendimiento")
                         .get(q_reservable("emprendimiento__"), pk=modalidad_id, activo=True))
        except Modalidad.DoesNotExist:
            raise Conflicto("Esta modalidad ya no recibe solicitudes.")
        fin, elegidos, cot, libres = cotizar(modalidad, inicio, fin, personas,
                                             adicionales_pedidos)
        if not libres:
            raise Conflicto("Las fechas elegidas no están disponibles para esta modalidad.")
        dias = dias_ocupados(modalidad.emprendimiento.tipo, inicio, fin)
        ultimo = dias[-1]
        if Reserva.objects.filter(viajero=viajero, modalidad=modalidad, estado="PENDIENTE",
                                  fecha_inicio__lte=ultimo,
                                  fecha_fin__gte=inicio).exists():
            raise Conflicto("Ya tienes una solicitud pendiente para esta modalidad en esas "
                            "fechas.")
        emp = modalidad.emprendimiento
        reserva = Reserva.objects.create(
            viajero=viajero, modalidad=modalidad, fecha_inicio=inicio, fecha_fin=fin,
            cantidad_personas=personas, precio_unitario=modalidad.precio,
            tipo_precio=modalidad.tipo_precio, politica_cancelacion=emp.politica_cancelacion,
            hora_inicio_servicio=(emp.hora_ingreso if emp.tipo == "ALOJAMIENTO" else
                                  modalidad.hora_inicio or HORA_INICIO_EXPERIENCIA_POR_DEFECTO),
            subtotal_modalidad=cot.subtotal_modalidad, total_adicionales=cot.total_adicionales,
            total_estimado=cot.total_estimado, mensaje_viajero=(mensaje or "")[:500])
        ReservaAdicional.objects.bulk_create([
            ReservaAdicional(reserva=reserva, adicional=linea["adicional"],
                             cantidad=linea["cantidad"],
                             precio_unitario=linea["precio_unitario"],
                             tipo_cobro=linea["tipo_cobro"], subtotal=linea["subtotal"])
            for linea in cot.lineas_adicionales])

        def avisar():
            registrar(viajero, "reserva.creada", "reserva", reserva.id,
                      {"codigo": reserva.codigo})
            notificar("nueva_solicitud", "Nueva solicitud de reserva",
                      f"{reserva.codigo} · {modalidad.nombre} · {personas} personas",
                      destinatario_id=emp.emprendedor_id,
                      enlace="/emprendedor/solicitudes", datos={"reserva_id": reserva.id})
        transaction.on_commit(avisar)
    return reserva


def simular_cancelacion(reserva, momento=None):
    momento = momento or timezone.now()
    if reserva.estado == "PENDIENTE":
        return {"puede_cancelar": True, "porcentaje_devolucion": None,
                "mensaje": "Tu solicitud aún no fue aprobada: puedes cancelarla sin costo."}
    if reserva.estado != "ACEPTADA":
        return {"puede_cancelar": False, "porcentaje_devolucion": None,
                "mensaje": "Esta reserva ya no se puede cancelar."}
    inicio = inicio_programado(reserva.fecha_inicio, reserva.hora_inicio_servicio)
    if momento >= inicio:
        return {"puede_cancelar": False, "porcentaje_devolucion": None,
                "mensaje": "La reserva ya comenzó; no se puede cancelar en la plataforma."}
    porcentaje = porcentaje_devolucion(reserva.politica_cancelacion, inicio, momento)
    nombre = reserva.get_politica_cancelacion_display().lower()
    return {"puede_cancelar": True, "porcentaje_devolucion": porcentaje,
            "mensaje": f"Si cancelas ahora te corresponde un {porcentaje} % de devolución "
                       f"según la política {nombre}."}


def cancelar_por_viajero(reserva, motivo=""):
    with transaction.atomic():
        reserva = Reserva.objects.select_for_update().get(pk=reserva.pk)
        ahora = timezone.now()
        sim = simular_cancelacion(reserva, ahora)
        if not sim["puede_cancelar"]:
            raise Conflicto(sim["mensaje"])
        era_aceptada = reserva.estado == "ACEPTADA"
        reserva.estado = "CANCELADA_VIAJERO"
        reserva.cancelada_en = ahora
        reserva.motivo_cancelacion = (motivo or "")[:1000]
        if era_aceptada:
            reserva.porcentaje_devolucion = sim["porcentaje_devolucion"]
            reserva.estado_reembolso = ("PENDIENTE" if reserva.pago_recibido
                                        and sim["porcentaje_devolucion"] > 0 else "NO_APLICA")
            Disponibilidad.objects.filter(reserva=reserva).delete()
        reserva.save()
        emp = reserva.modalidad.emprendimiento

        def avisar():
            registrar(reserva.viajero, "reserva.cancelada_viajero", "reserva", reserva.id,
                      {"porcentaje": reserva.porcentaje_devolucion})
            notificar("reserva_cancelada", "Reserva cancelada por el viajero",
                      f"{reserva.codigo} fue cancelada.", destinatario_id=emp.emprendedor_id,
                      enlace="/emprendedor/solicitudes", datos={"reserva_id": reserva.id})
        transaction.on_commit(avisar)
    return reserva


def puede_evaluar(reserva, hoy=None):
    hoy = hoy or timezone.localdate()
    return (reserva.estado == "ACEPTADA" and reserva.fecha_fin < hoy
            and (hoy - reserva.fecha_fin).days <= DIAS_PARA_EVALUAR
            and not hasattr(reserva, "evaluacion"))


def crear_evaluacion(reserva, datos):
    from apps.calificaciones.models import Evaluacion
    from apps.calificaciones.services import enviar_a_moderacion

    with transaction.atomic():
        reserva = Reserva.objects.select_for_update().get(pk=reserva.pk)
        if not puede_evaluar(reserva):
            raise Conflicto("Solo puedes evaluar una vez una reserva finalizada, dentro de los "
                            "30 días siguientes.")
        evaluacion = Evaluacion.objects.create(
            reserva=reserva, emprendimiento=reserva.modalidad.emprendimiento,
            viajero=reserva.viajero, **datos)
        enviar_a_moderacion(evaluacion)  # llega a "Reseñas por revisar" del panel de BioTour

        def avisar():
            registrar(reserva.viajero, "evaluacion.creada", "evaluacion", evaluacion.id)
            notificar("evaluacion_por_moderar", "Evaluación por moderar",
                      f"Nueva reseña de {evaluacion.emprendimiento.nombre}.", destinatario_rol="ADMIN",
                      enlace="/panel/resenas/",
                      datos={"evaluacion_id": evaluacion.id})
        transaction.on_commit(avisar)
    return evaluacion
