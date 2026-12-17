"""Vistas públicas de emprendimientos: buscador con filtros, ficha pública y "Quiero descubrir"."""
from django.core.paginator import Paginator
from django.shortcuts import render

from apps.estadisticas.servicios import registrar_busqueda, registrar_visita

from .busqueda import POR_PAGINA, buscar
from .descubrir import recomendar
from .ficha import obtener_ficha
from .forms import FiltroBusquedaForm
from .forms_descubrir import DescubrirForm
from .precios import con_precio_y_rango


def buscador(request):
    formulario = FiltroBusquedaForm(request.GET or None)
    filtros = formulario.filtros() if request.GET else {}
    resultados = buscar(**filtros)
    pagina = Paginator(resultados, POR_PAGINA).get_page(request.GET.get('pagina'))
    # Conserva los filtros al cambiar de página
    parametros = request.GET.copy()
    parametros.pop('pagina', None)
    # Estadísticas (T13): cada búsqueda con filtros se guarda de forma anónima; cambiar de página no cuenta.
    if request.GET and 'pagina' not in request.GET and formulario.is_valid():
        registrar_busqueda(pagina.paginator.count, comuna=filtros.get('comuna'), categoria=filtros.get('categoria'),
                           intereses=[i.nombre for i in filtros.get('intereses', [])])
    return render(request, 'emprendimientos/buscar.html', {
        'form': formulario, 'pagina': pagina, 'total': pagina.paginator.count,
        'tarjetas': con_precio_y_rango(pagina), 'parametros': parametros.urlencode(),
    })


def ficha(request, pk):
    datos = obtener_ficha(pk)
    # Estadísticas (T13): visita anónima a la ficha, con su comuna y el idioma del visitante.
    registrar_visita(datos['e'], comuna=datos['e'].comuna, idioma=getattr(request, 'LANGUAGE_CODE', None))
    return render(request, 'emprendimientos/ficha.html', datos)


def descubrir(request):
    formulario = DescubrirForm(request.GET or None)
    recomendaciones = None
    if request.GET and formulario.is_valid():
        d = formulario.cleaned_data
        recomendaciones = recomendar(list(d['intereses']), comuna=d['comuna'], personas=d['personas'],
                                     presupuesto_max=d['presupuesto_max'], tipo=d['tipo'])
    return render(request, 'emprendimientos/descubrir.html',
                  {'form': formulario, 'recomendaciones': recomendaciones})
