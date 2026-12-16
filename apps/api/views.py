"""API de integración con el módulo de Reservas (solo lectura)."""
from django.shortcuts import get_object_or_404
from rest_framework.permissions import AllowAny
from rest_framework.response import Response

from apps.afiliacion.models import Modalidad
from apps.emprendimientos.models import EstadoEmprendimiento, Emprendimiento

from .permisos import TokenModuloReservas
from .serializers import ESTADOS_VIGENTES, EmprendimientoReservasSerializer
from .vista import vista_portal

BASE = (Emprendimiento.objects.filter(tipo_formalizacion=Modalidad.FORMAL)
        .select_related('comuna', 'categoria', 'suscripcion', 'formal__politica')
        .prefetch_related('formal__politica__tramos'))


@vista_portal(['GET'], AllowAny)
def estado(request):
    """Permite al módulo de Reservas comprobar que la API está disponible."""
    return Response({'servicio': 'BioTour Portal', 'estado': 'ok'})


@vista_portal(['GET'], TokenModuloReservas)
def emprendimientos(request):
    """Lista los emprendimientos formales que hoy pueden recibir reservas."""
    vigentes = BASE.filter(estado=EstadoEmprendimiento.PUBLICADO, suscripcion__estado__in=ESTADOS_VIGENTES)
    return Response(EmprendimientoReservasSerializer(vigentes.order_by('nombre'), many=True).data)


@vista_portal(['GET'], TokenModuloReservas)
def emprendimiento(request, pk):
    """Detalle de un emprendimiento formal. Reservas consulta 'acepta_reservas' antes de confirmar."""
    return Response(EmprendimientoReservasSerializer(get_object_or_404(BASE, pk=pk)).data)
