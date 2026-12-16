"""Reservas (secciones 7.9 y 7.10).

La reserva COPIA el precio, la política de cancelación y la hora de inicio al momento
de solicitarse: si el prestador cambia algo después, la reserva no cambia (T&C).
"Finalizada" no se guarda: es ACEPTADA con fecha_fin anterior a hoy.
"""
from django.conf import settings
from django.db import models
from django.db.models import Q
from django.utils import timezone

from apps.catalogo.models import Modalidad, ServicioAdicional
from apps.comun.constantes import PoliticaCancelacion


class Reserva(models.Model):
    class Estado(models.TextChoices):
        PENDIENTE = "PENDIENTE", "Pendiente de respuesta"
        ACEPTADA = "ACEPTADA", "Aprobada"
        RECHAZADA = "RECHAZADA", "Rechazada"
        CANCELADA_VIAJERO = "CANCELADA_VIAJERO", "Cancelada por el viajero"
        CANCELADA_PRESTADOR = "CANCELADA_PRESTADOR", "Cancelada por el emprendedor"

    class EstadoReembolso(models.TextChoices):
        NO_APLICA = "NO_APLICA", "No aplica"
        PENDIENTE = "PENDIENTE", "Pendiente"
        REALIZADO = "REALIZADO", "Realizado"

    codigo = models.CharField(max_length=20, unique=True, editable=False)
    viajero = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT,
                                related_name="reservas", limit_choices_to={"rol": "VIAJERO"})
    modalidad = models.ForeignKey(Modalidad, on_delete=models.PROTECT, related_name="reservas")
    fecha_inicio = models.DateField()
    fecha_fin = models.DateField()
    cantidad_personas = models.PositiveSmallIntegerField()

    # Copias al momento de solicitar.
    precio_unitario = models.PositiveIntegerField()
    tipo_precio = models.CharField(max_length=18, choices=Modalidad.TipoPrecio.choices)
    politica_cancelacion = models.CharField(max_length=10,
                                            choices=PoliticaCancelacion.choices)
    hora_inicio_servicio = models.TimeField()

    # Calculados SIEMPRE por el backend (services.calcular_total).
    subtotal_modalidad = models.PositiveIntegerField()
    total_adicionales = models.PositiveIntegerField(default=0)
    total_estimado = models.PositiveIntegerField()

    mensaje_viajero = models.CharField(max_length=500, blank=True)
    estado = models.CharField(max_length=20, choices=Estado.choices, default=Estado.PENDIENTE)
    motivo_rechazo = models.TextField(blank=True)
    respondida_en = models.DateTimeField(null=True, blank=True)

    cancelada_en = models.DateTimeField(null=True, blank=True)
    motivo_cancelacion = models.TextField(blank=True)
    porcentaje_devolucion = models.PositiveSmallIntegerField(null=True, blank=True)
    estado_reembolso = models.CharField(max_length=10, choices=EstadoReembolso.choices,
                                        default=EstadoReembolso.NO_APLICA)
    reembolso_marcado_en = models.DateTimeField(null=True, blank=True)
    pago_recibido = models.BooleanField(default=False)
    pago_recibido_en = models.DateTimeField(null=True, blank=True)

    creada_en = models.DateTimeField(auto_now_add=True)
    actualizada_en = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "reserva"
        ordering = ["-creada_en"]
        indexes = [
            models.Index(fields=["modalidad", "estado"], name="res_modalidad_estado_idx"),
            models.Index(fields=["viajero", "creada_en"], name="res_viajero_creada_idx"),
            models.Index(fields=["estado", "fecha_inicio"], name="res_estado_inicio_idx"),
        ]
        constraints = [
            models.CheckConstraint(condition=Q(fecha_fin__gte=models.F("fecha_inicio")),
                                   name="res_fechas_validas"),
            models.CheckConstraint(condition=Q(cantidad_personas__gte=1),
                                   name="res_personas_positivas"),
            models.CheckConstraint(
                condition=Q(porcentaje_devolucion__isnull=True)
                | Q(porcentaje_devolucion__in=[0, 50, 100]),
                name="res_porcentaje_valido",
            ),
        ]

    def __str__(self):
        return self.codigo or f"Reserva {self.pk}"

    @property
    def emprendimiento(self):
        return self.modalidad.emprendimiento

    @property
    def finalizada(self):
        return self.estado == self.Estado.ACEPTADA and self.fecha_fin < timezone.localdate()

    def save(self, *args, **kwargs):
        if not self.codigo:
            self.codigo = generar_codigo()
        super().save(*args, **kwargs)


def generar_codigo():
    """BT-AAAA-NNN correlativo por año (BT-2026-001)."""
    anio = timezone.localdate().year
    prefijo = f"BT-{anio}-"
    ultimo = (Reserva.objects.filter(codigo__startswith=prefijo)
              .order_by("-codigo").values_list("codigo", flat=True).first())
    numero = int(ultimo.rsplit("-", 1)[1]) + 1 if ultimo else 1
    return f"{prefijo}{numero:03d}"


class ReservaAdicional(models.Model):
    reserva = models.ForeignKey(Reserva, on_delete=models.CASCADE, related_name="adicionales")
    adicional = models.ForeignKey(ServicioAdicional, on_delete=models.PROTECT,
                                  related_name="reservas")
    cantidad = models.PositiveSmallIntegerField(default=1)
    precio_unitario = models.PositiveIntegerField()
    tipo_cobro = models.CharField(max_length=18, choices=ServicioAdicional.TipoCobro.choices)
    subtotal = models.PositiveIntegerField()

    class Meta:
        db_table = "reserva_adicional"
        constraints = [
            models.UniqueConstraint(fields=["reserva", "adicional"], name="resadic_uniq"),
        ]

    def __str__(self):
        return f"{self.reserva} + {self.adicional.nombre}"
