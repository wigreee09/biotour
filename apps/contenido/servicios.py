"""
Contenido del portal que administra BioTour (HU-05).

La portada muestra el video y las fotos oficiales de BioTour (archivos reales, guardados en la nube),
los emprendimientos destacados y los próximos eventos de la provincia. El buscador, «¿Qué te mueve?» y los destinos
siguen el prototipo aprobado.
"""
from django.db.models import F, Q
from django.utils import timezone

from apps.catalogos.models import Comuna, Interes
from apps.emprendimientos.models import EstadoEmprendimiento, Emprendimiento, TipoMedio
from apps.emprendimientos.precios import PRESUPUESTOS, con_precio_y_rango

from .models import ContenidoPortal, Evento, SeccionContenido

MAX_DESTACADOS = 6
MAX_EVENTOS = 4
MAX_DESTINOS = 6

# Fotos de las tarjetas del inicio (static/img/portal/foto-N.jpg). Se cambian reemplazando esos archivos.
FOTO_INTERES = {'Naturaleza': 4, 'Aventura': 7, 'Gastronomía': 6, 'Cultura local': 3, 'Vida de campo': 2,
                'Fotografía': 8}
FOTO_COMUNA = {'Antuco': 1, 'Alto Biobío': 0, 'Santa Bárbara': 7, 'Los Ángeles': 5, 'Quilleco': 3}


def video_portada():
    return (ContenidoPortal.objects.filter(seccion=SeccionContenido.PORTADA, tipo=TipoMedio.VIDEO, activo=True)
            .order_by('orden').first())


def fotos_portada():
    return list(ContenidoPortal.objects.filter(seccion=SeccionContenido.PORTADA, tipo=TipoMedio.FOTO, activo=True)
                .order_by('orden'))


def destacados():
    return list(Emprendimiento.objects.filter(destacado=True, estado=EstadoEmprendimiento.PUBLICADO)
                .select_related('comuna', 'categoria').order_by('nombre')[:MAX_DESTACADOS])


def emprendimientos_portada():
    """Los destacados y, hasta completar la fila, otros publicados (los mejor calificados primero)."""
    lista = destacados()
    otros = (Emprendimiento.objects.filter(estado=EstadoEmprendimiento.PUBLICADO)
             .exclude(pk__in=[e.pk for e in lista]).select_related('comuna', 'categoria')
             .order_by(F('calificacion_promedio').desc(nulls_last=True), 'nombre'))
    return lista + list(otros[:MAX_DESTACADOS - len(lista)])


def intereses_portada():
    lista = list(Interes.objects.order_by('id_interes'))
    for i, interes in enumerate(lista):
        interes.foto = f'img/portal/foto-{FOTO_INTERES.get(interes.nombre, i % 10)}.jpg'
    return lista


def comunas_activas():
    return list(Comuna.objects.filter(activa=True))


def destinos():
    """Comunas de la primera etapa de BioTour, con su sector principal."""
    lista = list(Comuna.objects.filter(activa=True, etapa=1).order_by('id_comuna')[:MAX_DESTINOS])
    for i, comuna in enumerate(lista):
        comuna.foto = f'img/portal/foto-{FOTO_COMUNA.get(comuna.nombre, (i + 5) % 10)}.jpg'
    return lista


def proximos_eventos():
    hoy = timezone.localdate()
    return list(Evento.objects.filter(publicado=True)
                .filter(Q(fecha_fin__gte=hoy) | Q(fecha_fin__isnull=True, fecha_inicio__gte=hoy))
                .select_related('comuna').order_by('fecha_inicio')[:MAX_EVENTOS])


def portada():
    return {'video': video_portada(), 'fotos': fotos_portada(),
            'destacados': con_precio_y_rango(emprendimientos_portada()), 'eventos': proximos_eventos(),
            'intereses': intereses_portada(), 'destinos': destinos(), 'comunas': comunas_activas(),
            'presupuestos': PRESUPUESTOS, 'personas': range(1, 11)}
