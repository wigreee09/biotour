"""
Búsqueda pública de emprendimientos (HU-01).

Solo aparecen los emprendimientos PUBLICADOS. Un emprendimiento oculto o dado de baja
(por ejemplo, por membresía vencida) no se muestra. Los filtros se combinan entre sí;
con varios intereses aparecen los que tienen al menos uno de ellos, ordenados por coincidencias.
"""
from django.db.models import Count, Q

from .models import EstadoEmprendimiento, Emprendimiento
from .precios import filtrar_presupuesto

POR_PAGINA = 12


def buscar(q='', comuna=None, categoria=None, intereses=None, modalidad=None, presupuesto=None):
    resultado = (Emprendimiento.objects.filter(estado=EstadoEmprendimiento.PUBLICADO)
                 .select_related('comuna', 'categoria'))
    if q:
        resultado = resultado.filter(Q(nombre__icontains=q) | Q(descripcion__icontains=q) |
                                     Q(sector__icontains=q))
    if comuna:
        resultado = resultado.filter(comuna=comuna)
    if categoria:
        resultado = resultado.filter(categoria=categoria)
    if modalidad:
        resultado = resultado.filter(tipo_formalizacion=modalidad)
    resultado = filtrar_presupuesto(resultado, presupuesto)
    if intereses:
        resultado = (resultado.filter(intereses__in=intereses)
                     .annotate(coincidencias=Count('intereses', filter=Q(intereses__in=intereses), distinct=True))
                     .order_by('-coincidencias', '-destacado', 'nombre'))
    return resultado.distinct()
