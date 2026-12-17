"""
"Quiero descubrir" (HU-04): recomendaciones a partir de cuántas personas viajan, sus intereses y su presupuesto.

Se ordena por coincidencia de intereses, luego destacados y calificación. El presupuesto descarta lo que cuesta más
(ver precios.py). La capacidad depende de cada modalidad, por eso las personas se guardan para las estadísticas de
BioTour y se muestran al viajero como guía al reservar.
"""
from django.db.models import Count, F, Q

from apps.estadisticas.servicios import registrar_busqueda

from .models import EstadoEmprendimiento, Emprendimiento
from .precios import filtrar_presupuesto

MAX_RECOMENDACIONES = 6


def recomendar(intereses, comuna=None, personas=None, presupuesto_max=None, tipo=''):
    candidatos = (Emprendimiento.objects.filter(estado=EstadoEmprendimiento.PUBLICADO, intereses__in=intereses)
                  .select_related('comuna', 'categoria')
                  .annotate(coincidencias=Count('intereses', filter=Q(intereses__in=intereses), distinct=True))
                  .order_by('-coincidencias', '-destacado', F('calificacion_promedio').desc(nulls_last=True), 'nombre')
                  .distinct())
    if comuna:
        candidatos = candidatos.filter(comuna=comuna)
    if tipo:
        candidatos = candidatos.filter(tipo=tipo)
    candidatos = filtrar_presupuesto(candidatos, presupuesto_max)
    resultado = list(candidatos[:MAX_RECOMENDACIONES])
    nombres = {i.pk: i.nombre for i in intereses}
    for e in resultado:
        propios = set(e.intereses.filter(pk__in=nombres).values_list('pk', flat=True))
        e.intereses_en_comun = [nombre for pk, nombre in nombres.items() if pk in propios]
    registrar_busqueda(len(resultado), comuna=comuna, intereses=list(nombres.values()),
                       presupuesto_max=presupuesto_max, personas=personas)
    return resultado
