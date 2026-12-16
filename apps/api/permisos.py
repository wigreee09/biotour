"""
Autenticación del módulo de Reservas (CC-06).

El módulo de Reservas envía en cada petición el encabezado:
    Authorization: Bearer <RESERVAS_API_TOKEN>
El token se guarda en el .env (nunca en el código) y se compara en tiempo constante.
Si el token no está configurado, la API rechaza todas las peticiones.
"""
import hmac

from django.conf import settings
from rest_framework.permissions import BasePermission


class TokenModuloReservas(BasePermission):
    message = 'Token del módulo de Reservas inválido o ausente.'

    def has_permission(self, request, view):
        esperado = getattr(settings, 'RESERVAS_API_TOKEN', '') or ''
        encabezado = request.headers.get('Authorization', '')
        if not esperado or not encabezado.startswith('Bearer '):
            return False
        return hmac.compare_digest(encabezado[7:].strip(), esperado)
