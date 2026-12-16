"""
Contenido del portal que administra BioTour (HU-05).

La portada muestra el video y las fotos oficiales de BioTour (archivos reales, guardados en la nube),
los emprendimientos destacados y los próximos eventos de la provincia.
"""
from django.db.models import Q
from django.utils import timezone

from apps.emprendimientos.models import EstadoEmprendimiento, Emprendimiento, TipoMedio

from .models import ContenidoPortal, Evento, SeccionContenido

MAX_DESTACADOS = 6
MAX_EVENTOS = 4


def video_portada():
    return (ContenidoPortal.objects.filter(seccion=SeccionContenido.PORTADA, tipo=TipoMedio.VIDEO, activo=True)
            .order_by('orden').first())


def fotos_portada():
    return list(ContenidoPortal.objects.filter(seccion=SeccionContenido.PORTADA, tipo=TipoMedio.FOTO, activo=True)
                .order_by('orden'))


def destacados():
    return list(Emprendimiento.objects.filter(destacado=True, estado=EstadoEmprendimiento.PUBLICADO)
                .select_related('comuna', 'categoria').order_by('nombre')[:MAX_DESTACADOS])


def proximos_eventos():
    hoy = timezone.localdate()
    return list(Evento.objects.filter(publicado=True)
                .filter(Q(fecha_fin__gte=hoy) | Q(fecha_fin__isnull=True, fecha_inicio__gte=hoy))
                .select_related('comuna').order_by('fecha_inicio')[:MAX_EVENTOS])


def portada():
    return {'video': video_portada(), 'fotos': fotos_portada(), 'destacados': destacados(),
            'eventos': proximos_eventos()}
