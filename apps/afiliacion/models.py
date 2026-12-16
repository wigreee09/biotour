"""Modelos del módulo Afiliación: planes, solicitudes de los emprendedores y enlaces de corrección."""
import uuid

from django.conf import settings
from django.db import models
from django.db.models import Q
from django.utils import timezone

from apps.cuentas.validadores import validar_rut, validar_telefono_chile


class Plan(models.Model):
    id_plan = models.AutoField(primary_key=True)
    codigo = models.CharField(max_length=2, unique=True)
    nombre = models.CharField(max_length=40, unique=True)
    precio_mensual = models.PositiveIntegerField(null=True, blank=True, help_text='Vacío en el plan a convenir')
    dias_prueba = models.PositiveSmallIntegerField(default=15)
    descripcion = models.TextField(null=True, blank=True)
    beneficios = models.TextField(blank=True, help_text='Uno por línea, con la forma "Título: detalle" (Mi plan)')
    orden = models.PositiveSmallIntegerField(default=0)
    activo = models.BooleanField(default=True)

    class Meta:
        db_table = 'plan'
        ordering = ['codigo']
        verbose_name_plural = 'planes'
        constraints = [
            models.CheckConstraint(condition=Q(precio_mensual__isnull=True) | Q(precio_mensual__gt=0),
                                   name='chk_plan_precio'),
        ]

    def __str__(self):
        return self.nombre

    @property
    def id(self):
        return self.pk

    @property
    def es_a_convenir(self):
        return self.precio_mensual is None


class SituacionTributaria(models.TextChoices):
    CON_INICIO = 'CON_INICIO', 'Tengo inicio de actividades en el SII'
    SIN_INICIO = 'SIN_INICIO', 'Aún no tengo inicio de actividades'
    EN_TRAMITE = 'EN_TRAMITE', 'Estoy haciendo el trámite'


class TipoPersona(models.TextChoices):
    NATURAL = 'NATURAL', 'Persona natural'
    EMPRESA = 'EMPRESA', 'Empresa'


class EstadoSolicitud(models.TextChoices):
    PENDIENTE = 'PENDIENTE', 'Pendiente'
    OBSERVADA = 'OBSERVADA', 'Observada (debe corregir)'
    REENVIADA = 'REENVIADA', 'Reenviada'
    APROBADA = 'APROBADA', 'Aprobada'
    RECHAZADA = 'RECHAZADA', 'Rechazada'


class Modalidad(models.TextChoices):
    FORMAL = 'FORMAL', 'Formal (ficha completa, reservas y pago en línea)'
    INFORMAL = 'INFORMAL', 'Informal (perfil general y contacto por WhatsApp)'


class SolicitudAfiliacion(models.Model):
    id_solicitud = models.AutoField(primary_key=True)
    comuna = models.ForeignKey('catalogos.Comuna', on_delete=models.PROTECT, db_column='id_comuna')
    categoria = models.ForeignKey('catalogos.Categoria', on_delete=models.PROTECT, db_column='id_categoria')
    plan = models.ForeignKey(Plan, on_delete=models.PROTECT, db_column='id_plan')
    admin_revisor = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True,
                                      db_column='id_admin_revisor', related_name='solicitudes_revisadas')
    situacion_tributaria = models.CharField(max_length=12, choices=SituacionTributaria.choices)
    tipo_persona = models.CharField(max_length=10, choices=TipoPersona.choices)
    rut_solicitante = models.CharField(max_length=12, validators=[validar_rut])
    nombre_responsable = models.CharField(max_length=100)
    nombre_emprendimiento = models.CharField(max_length=120)
    telefono_privado = models.CharField(max_length=20, validators=[validar_telefono_chile])
    whatsapp = models.CharField(max_length=20, null=True, blank=True, validators=[validar_telefono_chile])
    email_contacto = models.EmailField(max_length=150)
    direccion_exacta = models.CharField(max_length=200)
    registro_sernatur = models.CharField(max_length=30, null=True, blank=True)
    descripcion_propuesta = models.TextField(null=True, blank=True)
    acepta_terminos = models.BooleanField()
    acepta_compromiso_calidad = models.BooleanField()
    estado = models.CharField(max_length=12, choices=EstadoSolicitud.choices, default=EstadoSolicitud.PENDIENTE)
    modalidad_aprobada = models.CharField(max_length=10, choices=Modalidad.choices, null=True, blank=True)
    motivo_resolucion = models.TextField(null=True, blank=True)
    campos_observados = models.JSONField(default=list, blank=True)
    fecha_postulacion = models.DateTimeField(default=timezone.now)
    fecha_resolucion = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = 'solicitud_afiliacion'
        ordering = ['-fecha_postulacion']
        verbose_name = 'solicitud de afiliación'
        verbose_name_plural = 'solicitudes de afiliación'
        indexes = [models.Index(fields=['estado', 'fecha_postulacion'], name='idx_solicitud_estado_fecha')]
        constraints = [
            models.CheckConstraint(condition=Q(situacion_tributaria__in=SituacionTributaria.values),
                                   name='chk_solicitud_situacion'),
            models.CheckConstraint(condition=Q(tipo_persona__in=TipoPersona.values), name='chk_solicitud_tipo_persona'),
            models.CheckConstraint(condition=Q(estado__in=EstadoSolicitud.values), name='chk_solicitud_estado'),
            models.CheckConstraint(condition=Q(modalidad_aprobada__isnull=True) | Q(modalidad_aprobada__in=Modalidad.values),
                                   name='chk_solicitud_modalidad'),
            # Solo se puede aprobar como FORMAL a quien declaró tener inicio de actividades.
            models.CheckConstraint(condition=~Q(modalidad_aprobada='FORMAL') | Q(situacion_tributaria='CON_INICIO'),
                                   name='chk_solicitud_formal_con_inicio'),
            models.CheckConstraint(condition=Q(acepta_terminos=True) & Q(acepta_compromiso_calidad=True),
                                   name='chk_solicitud_acepta_condiciones'),
        ]

    def __str__(self):
        return f'{self.nombre_emprendimiento} ({self.get_estado_display()})'


class EnlaceCorreccion(models.Model):
    """Enlace de un solo uso y sin vencimiento para corregir los campos observados (CC-10)."""
    id_enlace = models.AutoField(primary_key=True)
    solicitud = models.ForeignKey(SolicitudAfiliacion, on_delete=models.CASCADE, db_column='id_solicitud',
                                  related_name='enlaces')
    token = models.CharField(max_length=36, unique=True, default=uuid.uuid4, editable=False)
    usado = models.BooleanField(default=False)
    desactivado = models.BooleanField(default=False)
    fecha_creacion = models.DateTimeField(default=timezone.now)
    fecha_uso = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = 'enlace_correccion'
        verbose_name = 'enlace de corrección'
        verbose_name_plural = 'enlaces de corrección'

    @property
    def es_valido(self):
        return not self.usado and not self.desactivado

    def marcar_usado(self):
        self.usado = True
        self.fecha_uso = timezone.now()
        self.save(update_fields=['usado', 'fecha_uso'])
