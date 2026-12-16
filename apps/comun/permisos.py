"""Permisos por rol (sección 12.2). Se validan SIEMPRE en el backend."""
from rest_framework.permissions import BasePermission


class _EsRol(BasePermission):
    rol = None
    message = "No tienes permiso para realizar esta acción."

    def has_permission(self, request, view):
        u = request.user
        return bool(u and u.is_authenticated and u.rol == self.rol)


class EsViajero(_EsRol):
    rol = "VIAJERO"


class EsEmprendedor(_EsRol):
    rol = "EMPRENDEDOR"


class EsAdmin(_EsRol):
    rol = "ADMINISTRADOR"
