"""
Modelos del módulo Emprendimientos.

Se usa una generalización (supertipo y subtipos):
- Emprendimiento: lo común a todos (tabla única del Portal y de Reservas).
- EmprendimientoFormal: con inicio de actividades verificado. Puede tener modalidades, reservas y pago en línea.
- EmprendimientoInformal: sin inicio de actividades. Solo perfil general y contacto por WhatsApp
  (sin reservas ni pasarela de pago, por la Ley 21.713).
"""
import os
import uuid
from datetime import time

from django.conf import settings
from django.db import models
from django.db.models import Min, Q
from django.utils import timezone
from django.utils.deconstruct import deconstructible

from apps.afiliacion.models import Modalidad, TipoPersona
from apps.cuentas.validadores import (validar_documento, validar_foto, validar_rut, validar_telefono_chile,
                                      validar_video)


class EstadoEmprendimiento(models.TextChoices):
    PUBLICADO = 'PUBLICADO', 'Publicado'
    OCULTO = 'OCULTO', 'Oculto'
    DADO_DE_BAJA = 'DADO_DE_BAJA', 'Dado de baja'
    # Estados que vienen de Reservas: el prestador puede pausar y reactivar su propia publicación.
    BORRADOR = 'BORRADOR', 'Borrador'
    DESACTIVADO = 'DESACTIVADO', 'Desactivado'


class TipoServicio(models.TextChoices):
    ALOJAMIENTO = 'ALOJAMIENTO', 'Alojamiento'
    EXPERIENCIA = 'EXPERIENCIA', 'Experiencia'


class Subtipo(models.TextChoices):
    """Categorías del módulo de Reservas: detallan la categoría general del Portal."""
    CABANAS = 'CABANAS', 'Cabañas'
    CAMPING = 'CAMPING', 'Camping'
    HOSPEDAJE = 'HOSPEDAJE', 'Hospedaje'
    CANOPY = 'CANOPY', 'Canopy'
    CABALGATA = 'CABALGATA', 'Cabalgata'
    TOUR = 'TOUR', 'Tour'
    OTRA_EXPERIENCIA = 'OTRA_EXPERIENCIA', 'Otra experiencia'


# Categoría general del Portal -> categoría de Reservas (el prestador la puede detallar después).
SUBTIPO_POR_CATEGORIA = {'Hospedaje': Subtipo.HOSPEDAJE, 'Servicios turísticos': Subtipo.TOUR}


def tipo_servicio(subtipo):
    """Los alojamientos se reservan por noches; las experiencias, por día."""
    alojamientos = (Subtipo.CABANAS, Subtipo.CAMPING, Subtipo.HOSPEDAJE)
    return TipoServicio.ALOJAMIENTO if subtipo in alojamientos else TipoServicio.EXPERIENCIA


class Permanencia(models.TextChoices):
    NUEVO = 'NUEVO', 'Nuevo en BioTour'
    ACTIVO_DESTACADO = 'ACTIVO_DESTACADO', 'Activo destacado'
    ACTIVO = 'ACTIVO', 'Activo'
    EN_OBSERVACION = 'EN_OBSERVACION', 'En observación'
    SUSPENDIDO = 'SUSPENDIDO', 'Suspendido'


class Emprendimiento(models.Model):
    Estado, Tipo, Categoria, Permanencia = EstadoEmprendimiento, TipoServicio, Subtipo, Permanencia

    id_emprendimiento = models.AutoField(primary_key=True)
    solicitud = models.OneToOneField('afiliacion.SolicitudAfiliacion', on_delete=models.PROTECT,
                                     db_column='id_solicitud', related_name='emprendimiento')
    emprendedor = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, db_column='id_emprendedor',
                                    related_name='emprendimientos')
    comuna = models.ForeignKey('catalogos.Comuna', on_delete=models.PROTECT, db_column='id_comuna')
    categoria = models.ForeignKey('catalogos.Categoria', on_delete=models.PROTECT, db_column='id_categoria')
    nombre = models.CharField(max_length=150)
    descripcion = models.TextField()
    sector = models.CharField(max_length=120, null=True, blank=True)
    latitud_aprox = models.DecimalField(max_digits=8, decimal_places=5, null=True, blank=True)
    longitud_aprox = models.DecimalField(max_digits=8, decimal_places=5, null=True, blank=True)
    tipo_formalizacion = models.CharField(max_length=10, choices=Modalidad.choices)
    estado = models.CharField(max_length=12, choices=EstadoEmprendimiento.choices,
                              default=EstadoEmprendimiento.PUBLICADO)
    destacado = models.BooleanField(default=False)
    es_ejemplo = models.BooleanField(default=False, help_text='Contenido de demostración')
    calificacion_promedio = models.DecimalField(max_digits=3, decimal_places=2, null=True, blank=True,
                                                help_text='Se muestra con un decimal')
    total_resenas = models.PositiveIntegerField(default=0)
    fecha_publicacion = models.DateTimeField(null=True, blank=True)
    intereses = models.ManyToManyField('catalogos.Interes', through='EmprendimientoInteres',
                                       related_name='emprendimientos', blank=True)

    # ---- Ficha de reserva (la edita el prestador en el Espacio Emprendedor) ----
    tipo = models.CharField(max_length=12, choices=TipoServicio.choices, default=TipoServicio.EXPERIENCIA)
    subtipo = models.CharField('categoría de Reservas', max_length=20, choices=Subtipo.choices,
                               default=Subtipo.OTRA_EXPERIENCIA, db_index=True)
    # Privados: solo los ven el dueño y el viajero con su reserva aceptada.
    direccion_exacta = models.CharField(max_length=255, blank=True)
    latitud = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    longitud = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    indicaciones_acceso = models.TextField(blank=True)
    hora_ingreso = models.TimeField(default=time(15, 0))
    hora_salida = models.TimeField(default=time(12, 0))
    incluye = models.TextField(blank=True)
    no_incluye = models.TextField(blank=True)
    restricciones = models.TextField(blank=True)
    requisitos_participacion = models.TextField(blank=True)
    condiciones_seguridad = models.TextField(blank=True)
    normas = models.TextField(blank=True)
    accesible = models.BooleanField(default=False)
    accesibilidad_detalle = models.TextField(blank=True)
    actividades = models.ManyToManyField('catalogo.Actividad', blank=True, related_name='emprendimientos',
                                         db_table='emprendimiento_actividad')
    estado_permanencia = models.CharField(max_length=18, choices=Permanencia.choices, default=Permanencia.NUEVO)
    precio_desde = models.PositiveIntegerField(null=True, blank=True, db_index=True,
                                               help_text='Se calcula con las modalidades activas')
    google_place_id = models.CharField(max_length=255, blank=True)
    creado_en = models.DateTimeField(default=timezone.now, editable=False)
    actualizado_en = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'emprendimiento'
        ordering = ['-destacado', 'nombre']
        indexes = [
            models.Index(fields=['estado', 'comuna'], name='idx_emp_estado_comuna'),
            models.Index(fields=['estado', 'categoria'], name='idx_emp_estado_categoria'),
            models.Index(fields=['estado', 'tipo_formalizacion'], name='idx_emp_estado_tipo'),
            models.Index(fields=['estado', 'calificacion_promedio'], name='idx_emp_estado_calif'),
        ]
        constraints = [
            models.CheckConstraint(condition=Q(tipo_formalizacion__in=Modalidad.values), name='chk_emp_tipo'),
            models.CheckConstraint(condition=Q(estado__in=EstadoEmprendimiento.values), name='chk_emp_estado'),
            models.CheckConstraint(condition=Q(calificacion_promedio__isnull=True) |
                                   Q(calificacion_promedio__gte=1, calificacion_promedio__lte=5),
                                   name='chk_emp_calificacion'),
            models.CheckConstraint(condition=Q(tipo__in=TipoServicio.values), name='chk_emp_servicio'),
        ]

    def __str__(self):
        return self.nombre

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        if getattr(self, '_politica_cambiada', False):
            self.formal.save(update_fields=['politica'])
            self._politica_cambiada = False

    @property
    def id(self):
        return self.pk

    @property
    def es_formal(self):
        return self.tipo_formalizacion == Modalidad.FORMAL

    @property
    def portada(self):
        generales = self.medios.filter(modalidad__isnull=True)
        return generales.filter(es_portada=True).first() or generales.order_by('orden').first()

    @property
    def fotos(self):
        """Fotos publicadas, con la portada primero (usa lo precargado con prefetch_related('medios'))."""
        fotos = [m for m in self.medios.all() if m.tipo == TipoMedio.FOTO]
        return sorted(fotos, key=lambda m: (not m.es_portada, m.orden))

    @property
    def politica_cancelacion(self):
        """Código de la política (la única está en EmprendimientoFormal). Sin elegir rige la moderada."""
        formal = getattr(self, 'formal', None)
        return formal.politica.codigo if formal and formal.politica else 'MODERADA'

    @politica_cancelacion.setter
    def politica_cancelacion(self, codigo):
        from apps.catalogos.models import PoliticaCancelacion
        self.formal.politica = PoliticaCancelacion.objects.get(nombre__iexact=codigo)
        self._politica_cambiada = True

    def recalcular_precio_desde(self):
        self.precio_desde = self.modalidades.filter(activo=True).aggregate(m=Min('precio'))['m']
        Emprendimiento.objects.filter(pk=self.pk).update(precio_desde=self.precio_desde)
        return self.precio_desde


class EmprendimientoFormal(models.Model):
    emprendimiento = models.OneToOneField(Emprendimiento, on_delete=models.CASCADE, primary_key=True,
                                          db_column='id_emprendimiento', related_name='formal')
    tipo_persona = models.CharField(max_length=10, choices=TipoPersona.choices)
    rut = models.CharField(max_length=12, unique=True, validators=[validar_rut])
    razon_social = models.CharField(max_length=150, null=True, blank=True)
    inicio_actividades_verificado = models.BooleanField(default=False)
    fecha_verificacion = models.DateTimeField(null=True, blank=True)
    admin_verificador = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True,
                                          blank=True, db_column='id_admin_verificador', related_name='+')
    registro_sernatur = models.CharField(max_length=60, null=True, blank=True)
    politica = models.ForeignKey('catalogos.PoliticaCancelacion', on_delete=models.PROTECT, null=True, blank=True,
                                 db_column='id_politica')
    condiciones = models.TextField(null=True, blank=True)

    class Meta:
        db_table = 'emprendimiento_formal'
        verbose_name = 'emprendimiento formal'
        verbose_name_plural = 'emprendimientos formales'
        constraints = [
            models.CheckConstraint(condition=Q(tipo_persona__in=TipoPersona.values), name='chk_formal_tipo_persona'),
        ]

    def __str__(self):
        return f'{self.emprendimiento} (formal)'


class EstadoFormalizacion(models.TextChoices):
    PENDIENTE = 'PENDIENTE', 'Pendiente'
    EN_TRAMITE = 'EN_TRAMITE', 'En trámite'
    SOLICITA_CAMBIO = 'SOLICITA_CAMBIO', 'Solicita pasar a formal'


class EmprendimientoInformal(models.Model):
    emprendimiento = models.OneToOneField(Emprendimiento, on_delete=models.CASCADE, primary_key=True,
                                          db_column='id_emprendimiento', related_name='informal')
    whatsapp = models.CharField(max_length=20, validators=[validar_telefono_chile])
    estado_formalizacion = models.CharField(max_length=15, choices=EstadoFormalizacion.choices,
                                            default=EstadoFormalizacion.PENDIENTE)
    fecha_limite_formalizacion = models.DateField(null=True, blank=True)

    class Meta:
        db_table = 'emprendimiento_informal'
        verbose_name = 'emprendimiento informal'
        verbose_name_plural = 'emprendimientos informales'
        constraints = [
            models.CheckConstraint(condition=Q(estado_formalizacion__in=EstadoFormalizacion.values),
                                   name='chk_informal_estado'),
        ]

    def __str__(self):
        return f'{self.emprendimiento} (informal)'

    @property
    def enlace_whatsapp(self):
        numero = ''.join(c for c in self.whatsapp if c.isdigit())
        return f'https://wa.me/{numero}'


class EmprendimientoInteres(models.Model):
    emprendimiento = models.ForeignKey(Emprendimiento, on_delete=models.CASCADE, db_column='id_emprendimiento')
    interes = models.ForeignKey('catalogos.Interes', on_delete=models.CASCADE, db_column='id_interes')

    class Meta:
        db_table = 'emprendimiento_interes'
        constraints = [
            models.UniqueConstraint(fields=['emprendimiento', 'interes'], name='uq_emprendimiento_interes'),
        ]


@deconstructible
class RutaArchivo:
    """Genera una clave única para el almacenamiento de objetos: carpeta/año/mes/uuid.ext"""

    def __init__(self, carpeta):
        self.carpeta = carpeta

    def __call__(self, instancia, nombre):
        ext = os.path.splitext(nombre)[1].lower()
        return f'{self.carpeta}/{timezone.now():%Y/%m}/{uuid.uuid4().hex}{ext}'


def ruta_archivo(carpeta):
    return RutaArchivo(carpeta)


class TipoMedio(models.TextChoices):
    FOTO = 'FOTO', 'Foto'
    VIDEO = 'VIDEO', 'Video'


class MediaEmprendimiento(models.Model):
    id_media = models.AutoField(primary_key=True)
    emprendimiento = models.ForeignKey(Emprendimiento, on_delete=models.CASCADE, db_column='id_emprendimiento',
                                       related_name='medios')
    modalidad = models.ForeignKey('catalogo.Modalidad', on_delete=models.CASCADE, null=True, blank=True,
                                  related_name='fotos', help_text='Vacío: foto general del emprendimiento')
    tipo = models.CharField(max_length=6, choices=TipoMedio.choices)
    archivo = models.FileField(upload_to=ruta_archivo('emprendimientos'), max_length=255, unique=True,
                               db_column='clave_objeto')
    texto_alternativo = models.CharField(max_length=200, blank=True,
                                         help_text='Describe la imagen para quien usa lector de pantalla')
    orden = models.PositiveSmallIntegerField(default=0)
    es_portada = models.BooleanField(default=False)
    subido_por = models.CharField(max_length=15, default='EMPRENDEDOR')
    fecha_subida = models.DateTimeField(default=timezone.now)

    class Meta:
        db_table = 'media_emprendimiento'
        ordering = ['orden']
        verbose_name = 'foto o video'
        verbose_name_plural = 'fotos y videos'
        constraints = [models.CheckConstraint(condition=Q(tipo__in=TipoMedio.values), name='chk_media_tipo')]

    def clean(self):
        if self.archivo and hasattr(self.archivo, 'size'):
            (validar_video if self.tipo == TipoMedio.VIDEO else validar_foto)(self.archivo)

    @property
    def id(self):
        return self.pk

    @property
    def url_publica(self):
        return self.archivo.url


class TipoDocumento(models.TextChoices):
    INICIO_ACTIVIDADES = 'INICIO_ACTIVIDADES', 'Comprobante de inicio de actividades'
    PATENTE = 'PATENTE', 'Patente municipal'
    SERNATUR = 'SERNATUR', 'Registro Sernatur'


class EstadoDocumento(models.TextChoices):
    PENDIENTE = 'PENDIENTE', 'Pendiente'
    APROBADO = 'APROBADO', 'Aprobado'
    RECHAZADO = 'RECHAZADO', 'Rechazado'


class DocumentoFormalizacion(models.Model):
    id_documento = models.AutoField(primary_key=True)
    emprendimiento = models.ForeignKey(Emprendimiento, on_delete=models.CASCADE, db_column='id_emprendimiento',
                                       related_name='documentos')
    tipo = models.CharField(max_length=20, choices=TipoDocumento.choices)
    archivo = models.FileField(upload_to=ruta_archivo('documentos'), max_length=255, unique=True,
                               db_column='clave_objeto', validators=[validar_documento])
    estado = models.CharField(max_length=10, choices=EstadoDocumento.choices, default=EstadoDocumento.PENDIENTE)
    fecha_subida = models.DateTimeField(default=timezone.now)
    fecha_revision = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = 'documento_formalizacion'
        ordering = ['-fecha_subida']
        verbose_name = 'documento de formalización'
        verbose_name_plural = 'documentos de formalización'
        constraints = [
            models.CheckConstraint(condition=Q(tipo__in=TipoDocumento.values), name='chk_documento_tipo'),
            models.CheckConstraint(condition=Q(estado__in=EstadoDocumento.values), name='chk_documento_estado'),
        ]