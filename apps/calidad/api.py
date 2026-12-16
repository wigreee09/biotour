"""
Entrada de reseñas desde el módulo de Reservas: POST /api/v1/resenas/

Usa la misma regla de seguridad que el resto de la API: encabezado
    Authorization: Bearer <RESERVAS_API_TOKEN>
comparado en tiempo constante. Sin token configurado, se rechaza todo.
"""
import hmac

from django.conf import settings
from django.core.exceptions import ValidationError
from rest_framework import status
from rest_framework.permissions import BasePermission
from rest_framework.response import Response

from apps.api.vista import vista_portal

from .resenas import recibir_resena


class TokenReservas(BasePermission):
    message = 'Token del módulo de Reservas inválido o ausente.'

    def has_permission(self, request, view):
        esperado = getattr(settings, 'RESERVAS_API_TOKEN', '') or ''
        encabezado = request.headers.get('Authorization', '')
        if not esperado or not encabezado.startswith('Bearer '):
            return False
        return hmac.compare_digest(encabezado[7:].strip(), esperado)


@vista_portal(['POST'], TokenReservas)
def recibir(request):
    d = request.data
    try:
        resena = recibir_resena(d.get('id_emprendimiento'), d.get('id_reserva'), d.get('nombre_viajero'),
                                d.get('calificacion'), d.get('comentario', ''))
    except ValidationError as error:
        return Response({'error': ' '.join(error.messages)}, status=status.HTTP_400_BAD_REQUEST)
    return Response({'id_resena': resena.pk, 'estado': resena.estado}, status=status.HTTP_201_CREATED)
