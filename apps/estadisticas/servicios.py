"""
Estadísticas del portal (HU-06).

Se guardan datos anónimos: qué ficha se visitó, desde qué idioma y qué se buscó.
No se guarda quién lo hizo. El resumen muestra visitas, búsquedas y solicitudes;
nunca muestra ventas ni reservas de los emprendedores.
"""
from collections import Counter
from datetime import timedelta

from django.db.models import Avg, Count, DurationField, ExpressionWrapper, F, Q
from django.utils import timezone

from apps.afiliacion.models import EstadoSolicitud, Modalidad, SolicitudAfiliacion

from .models import RegistroBusqueda, RegistroVisita

PERIODOS = {7: 'Últimos 7 días', 30: 'Últimos 30 días', 90: 'Últimos 90 días'}


def registrar_visita(emprendimiento=None, comuna=None, idioma=None):
    """Se llama desde la ficha pública cada vez que alguien la abre."""
    return RegistroVisita.objects.create(emprendimiento=emprendimiento, comuna=comuna,
                                         idioma=(idioma or '')[:2] or None)


def registrar_busqueda(cantidad_resultados, comuna=None, categoria=None, intereses=None,
                       presupuesto_max=None, personas=None):
    """Se llama desde el buscador cada vez que alguien filtra."""
    return RegistroBusqueda.objects.create(
        cantidad_resultados=cantidad_resultados, comuna=comuna, categoria=categoria,
        intereses=list(intereses or []), presupuesto_max=presupuesto_max, personas=personas)


def _con_porcentaje(filas, total):
    return [dict(f, porcentaje=round(100 * f['total'] / total) if total else 0) for f in filas]


def resumen(dias=30):
    """Arma todos los números que muestra el panel para el periodo elegido."""
    desde = timezone.now() - timedelta(days=dias)
    visitas = RegistroVisita.objects.filter(fecha_hora__gte=desde)
    busquedas = RegistroBusqueda.objects.filter(fecha_hora__gte=desde)
    solicitudes = SolicitudAfiliacion.objects.filter(fecha_postulacion__gte=desde)

    total_visitas = visitas.count()
    total_busquedas = busquedas.count()
    total_solicitudes = solicitudes.count()

    top_fichas = (visitas.exclude(emprendimiento=None)
                  .values('emprendimiento__nombre').annotate(total=Count('id_visita')).order_by('-total')[:10])
    por_comuna = (visitas.exclude(comuna=None)
                  .values('comuna__nombre').annotate(total=Count('id_visita')).order_by('-total'))
    por_idioma = visitas.values('idioma').annotate(total=Count('id_visita')).order_by('-total')

    comunas_buscadas = (busquedas.exclude(comuna=None)
                        .values('comuna__nombre').annotate(total=Count('id_busqueda')).order_by('-total'))
    categorias_buscadas = (busquedas.exclude(categoria=None)
                           .values('categoria__nombre').annotate(total=Count('id_busqueda')).order_by('-total'))
    contador_intereses = Counter(i for lista in busquedas.values_list('intereses', flat=True) for i in (lista or []))
    intereses = [{'nombre': n, 'total': t} for n, t in contador_intereses.most_common(10)]
    sin_resultados = busquedas.filter(cantidad_resultados=0).count()

    por_estado = {e: 0 for e in EstadoSolicitud.values}
    for fila in solicitudes.values('estado').annotate(total=Count('id_solicitud')):
        por_estado[fila['estado']] = fila['total']
    aprobadas = solicitudes.filter(estado=EstadoSolicitud.APROBADA)
    duracion = ExpressionWrapper(F('fecha_resolucion') - F('fecha_postulacion'), output_field=DurationField())
    promedio = aprobadas.exclude(fecha_resolucion=None).aggregate(p=Avg(duracion))['p']

    nombres_idioma = {'es': 'Español', 'en': 'Inglés', 'pt': 'Portugués', None: 'Sin dato'}
    return {
        'dias': dias,
        'periodo': PERIODOS.get(dias, f'Últimos {dias} días'),
        'total_visitas': total_visitas,
        'total_busquedas': total_busquedas,
        'total_solicitudes': total_solicitudes,
        'busquedas_sin_resultados': sin_resultados,
        'porcentaje_sin_resultados': round(100 * sin_resultados / total_busquedas) if total_busquedas else 0,
        'top_fichas': _con_porcentaje(list(top_fichas), total_visitas),
        'visitas_por_comuna': _con_porcentaje(list(por_comuna), total_visitas),
        'visitas_por_idioma': _con_porcentaje(
            [{'nombre': nombres_idioma.get(f['idioma'], f['idioma']), 'total': f['total']} for f in por_idioma],
            total_visitas),
        'comunas_buscadas': _con_porcentaje(list(comunas_buscadas), total_busquedas),
        'categorias_buscadas': _con_porcentaje(list(categorias_buscadas), total_busquedas),
        'intereses_buscados': _con_porcentaje(intereses, total_busquedas),
        'solicitudes_por_estado': [
            {'nombre': EstadoSolicitud(e).label, 'total': t} for e, t in por_estado.items()],
        'aprobadas_formal': aprobadas.filter(modalidad_aprobada=Modalidad.FORMAL).count(),
        'aprobadas_informal': aprobadas.filter(modalidad_aprobada=Modalidad.INFORMAL).count(),
        'dias_promedio_resolucion': round(promedio.total_seconds() / 86400, 1) if promedio else None,
    }
