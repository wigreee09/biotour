"""Vistas del portal público."""
from django.shortcuts import render

from apps.contenido.servicios import portada


def inicio(request):
    return render(request, 'portal/inicio.html', portada())
