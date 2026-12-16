"""Datos que BioTour comparte con el módulo de Reservas: solo emprendimientos formales."""
from rest_framework import serializers

from apps.emprendimientos.models import EstadoEmprendimiento, Emprendimiento
from apps.membresias.models import EstadoSuscripcion

ESTADOS_VIGENTES = (EstadoSuscripcion.EN_PRUEBA, EstadoSuscripcion.ACTIVA)


def acepta_reservas(emprendimiento):
    """Un emprendimiento recibe reservas solo si es formal, está publicado y su membresía está vigente."""
    suscripcion = getattr(emprendimiento, 'suscripcion', None)
    return (emprendimiento.es_formal and emprendimiento.estado == EstadoEmprendimiento.PUBLICADO
            and suscripcion is not None and suscripcion.estado in ESTADOS_VIGENTES)


class EmprendimientoReservasSerializer(serializers.ModelSerializer):
    id = serializers.IntegerField(source='id_emprendimiento')
    id_emprendedor = serializers.IntegerField(source='emprendedor_id')
    comuna = serializers.CharField(source='comuna.nombre')
    categoria = serializers.CharField(source='categoria.nombre')
    acepta_reservas = serializers.SerializerMethodField()
    politica_cancelacion = serializers.SerializerMethodField()

    class Meta:
        model = Emprendimiento
        fields = ['id', 'id_emprendedor', 'nombre', 'comuna', 'categoria', 'estado', 'acepta_reservas',
                  'politica_cancelacion']

    def get_acepta_reservas(self, obj):
        return acepta_reservas(obj)

    def get_politica_cancelacion(self, obj):
        formal = getattr(obj, 'formal', None)
        if not formal or not formal.politica:
            return None
        return {
            'nombre': formal.politica.nombre,
            'tramos': [{'horas_antes': t.horas_antes, 'porcentaje_reembolso': t.porcentaje_reembolso}
                       for t in formal.politica.tramos.all()],
        }
