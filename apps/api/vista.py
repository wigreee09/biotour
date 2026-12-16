"""
Vistas de la API del Portal (/api/v1/).

Los valores generales de DRF son los del módulo de Reservas (JWT y su formato de errores). Esta API conserva los
suyos: token fijo del módulo, respuestas JSON, 120 consultas por minuto y errores con "detail".
"""
from rest_framework.decorators import (api_view, authentication_classes, permission_classes, renderer_classes,
                                       throttle_classes)
from rest_framework.renderers import JSONRenderer
from rest_framework.throttling import AnonRateThrottle
from rest_framework.views import exception_handler


def vista_portal(metodos, permiso):
    def decorador(funcion):
        for aplicar in (authentication_classes([]), permission_classes([permiso]), renderer_classes([JSONRenderer]),
                        throttle_classes([AnonRateThrottle])):
            funcion = aplicar(funcion)
        vista = api_view(metodos)(funcion)
        vista.cls.get_exception_handler = lambda self: exception_handler
        return vista
    return decorador
