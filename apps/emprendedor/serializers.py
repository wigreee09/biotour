from rest_framework import serializers

from apps.catalogo.models import Emprendimiento, Modalidad, ServicioAdicional
from apps.catalogo.serializers import (ClasificacionSerializer, FotoSerializer,
                                       calificacion_publica)
from apps.comun.constantes import PoliticaCancelacion
from apps.reservas.services import POLITICAS_DESCRIPCION

EDITABLES = ["hora_ingreso", "hora_salida", "incluye", "no_incluye", "restricciones",
             "requisitos_participacion", "condiciones_seguridad", "normas",
             "politica_cancelacion", "estado"]

MENSAJE_INFORMAL = ("Los emprendimientos informales no reciben reservas en línea. Cuando tengas inicio de "
                    "actividades, pide a BioTour el cambio a formal.")

EXPLICACION_PERMANENCIA = {
    "NUEVO": "Aún no tienes evaluaciones publicadas: apareces como «Nuevo en BioTour».",
    "ACTIVO_DESTACADO": "¡Excelente! Tu promedio es 4,5 o más.",
    "ACTIVO": "Tu promedio está entre 4,0 y 4,4.",
    "EN_OBSERVACION": "Tu promedio está bajo 4,0. Si baja de 3,0 con 5 o más evaluaciones, "
                      "BioTour revisará tu permanencia.",
    "SUSPENDIDO": "Tu promedio es menor a 3,0 con 5 o más evaluaciones. BioTour revisará tu caso.",
}


class ModalidadSerializer(serializers.ModelSerializer):
    tipo_precio_nombre = serializers.CharField(source="get_tipo_precio_display", read_only=True)
    fotos = FotoSerializer(many=True, read_only=True)

    class Meta:
        model = Modalidad
        fields = ["id", "nombre", "descripcion", "caracteristicas", "precio", "tipo_precio",
                  "tipo_precio_nombre", "capacidad_minima", "capacidad_maxima",
                  "duracion_minutos", "hora_inicio", "activo", "orden", "fotos"]

    def validate(self, datos):
        minimo = datos.get("capacidad_minima", getattr(self.instance, "capacidad_minima", 1))
        maximo = datos.get("capacidad_maxima", getattr(self.instance, "capacidad_maxima", None))
        if maximo is not None and minimo > maximo:
            raise serializers.ValidationError(
                {"capacidad_minima": ["La capacidad mínima no puede superar la máxima."]})
        return datos


class AdicionalSerializer(serializers.ModelSerializer):
    tipo_cobro_nombre = serializers.CharField(source="get_tipo_cobro_display", read_only=True)
    modalidades = serializers.PrimaryKeyRelatedField(many=True, queryset=Modalidad.objects.none(),
                                                     required=False)

    class Meta:
        model = ServicioAdicional
        fields = ["id", "nombre", "descripcion", "precio", "tipo_cobro", "tipo_cobro_nombre",
                  "cantidad_maxima", "activo", "modalidades"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        emp = self.context.get("emprendimiento")
        if emp is not None:
            self.fields["modalidades"].child_relation.queryset = emp.modalidades.all()

    def validate(self, datos):
        tipo = datos.get("tipo_cobro", getattr(self.instance, "tipo_cobro", None))
        maximo = datos.get("cantidad_maxima", getattr(self.instance, "cantidad_maxima", None))
        if tipo == "POR_UNIDAD" and not maximo:
            raise serializers.ValidationError(
                {"cantidad_maxima": ["Indica la cantidad máxima para cobros por unidad."]})
        return datos


class EmprendimientoPrestadorSerializer(ClasificacionSerializer):
    """Vista COMPLETA para el dueño (incluye sus datos privados)."""

    estado_nombre = serializers.CharField(source="get_estado_display")
    permanencia_nombre = serializers.CharField(source="get_estado_permanencia_display")
    permanencia_explicacion = serializers.SerializerMethodField()
    fotos = FotoSerializer(many=True)
    actividades = serializers.SlugRelatedField(many=True, read_only=True, slug_field="nombre")
    modalidades = ModalidadSerializer(many=True)
    adicionales = AdicionalSerializer(many=True)
    calificacion = serializers.SerializerMethodField()
    politica = serializers.SerializerMethodField()

    class Meta:
        model = Emprendimiento
        fields = ["id", "nombre", "descripcion", "tipo", "categoria", "categoria_nombre",
                  "comuna", "comuna_nombre", "sector", "direccion_exacta", "latitud", "longitud",
                  "indicaciones_acceso", "accesible", "accesibilidad_detalle", "actividades",
                  "estado", "estado_nombre", "estado_permanencia", "permanencia_nombre",
                  "permanencia_explicacion", "calificacion", "precio_desde", "fotos",
                  "modalidades", "adicionales", "politica"] + EDITABLES[:-2]

    def get_calificacion(self, obj):
        datos = calificacion_publica(obj)
        datos["promedio_real"] = (float(obj.calificacion_promedio)
                                  if obj.calificacion_promedio is not None else None)
        return datos

    def get_politica(self, obj):
        return {"codigo": obj.politica_cancelacion,
                **POLITICAS_DESCRIPCION[obj.politica_cancelacion]}

    def get_permanencia_explicacion(self, obj):
        return EXPLICACION_PERMANENCIA.get(obj.estado_permanencia, "")


class EdicionDirectaSerializer(serializers.ModelSerializer):
    politica_cancelacion = serializers.ChoiceField(choices=PoliticaCancelacion.choices, required=False)

    class Meta:
        model = Emprendimiento
        fields = EDITABLES

    def validate_politica_cancelacion(self, valor):
        if not self.instance.es_formal:
            raise serializers.ValidationError(MENSAJE_INFORMAL)
        return valor

    def validate_estado(self, valor):
        actual = self.instance.estado
        if valor not in ("PUBLICADO", "DESACTIVADO") or actual not in ("PUBLICADO", "DESACTIVADO"):
            raise serializers.ValidationError(
                "Solo puedes pausar o reactivar un emprendimiento publicado. Si está suspendido "
                "o en borrador, contacta a BioTour.")
        return valor
