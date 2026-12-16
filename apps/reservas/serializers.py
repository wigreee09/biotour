from rest_framework import serializers

from apps.calificaciones.models import Evaluacion


class AdicionalPedidoSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    cantidad = serializers.IntegerField(min_value=1, default=1)


class SolicitudSerializer(serializers.Serializer):
    modalidad_id = serializers.IntegerField()
    fecha_inicio = serializers.DateField()
    fecha_fin = serializers.DateField(required=False, allow_null=True)
    cantidad_personas = serializers.IntegerField(min_value=1)
    adicionales = AdicionalPedidoSerializer(many=True, required=False, default=list)
    mensaje_viajero = serializers.CharField(max_length=500, required=False, allow_blank=True)
    acepta_politica_cancelacion = serializers.BooleanField()

    def validate_acepta_politica_cancelacion(self, valor):
        if not valor:
            raise serializers.ValidationError("Debes leer y aceptar la política de cancelación.")
        return valor


class EvaluacionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Evaluacion
        fields = ["calificacion_general", "atencion", "limpieza", "cumplimiento",
                  "calidad_seguridad", "precio_calidad", "comentario"]
        extra_kwargs = {"calificacion_general": {"required": True}}
