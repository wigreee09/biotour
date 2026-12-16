"""Control de acceso por rol, verificado en el servidor (no solo ocultando botones)."""
from functools import wraps

from django.contrib.auth.views import redirect_to_login
from django.core.exceptions import PermissionDenied


def rol_requerido(*roles):
    """Decorador: solo deja pasar a usuarios con alguno de los roles indicados."""
    def decorador(vista):
        @wraps(vista)
        def envoltura(request, *args, **kwargs):
            if not request.user.is_authenticated:
                return redirect_to_login(request.get_full_path())
            if request.user.rol not in roles:
                raise PermissionDenied('No tienes permiso para entrar a esta sección.')
            return vista(request, *args, **kwargs)
        return envoltura
    return decorador


def solo_administrador(vista):
    return rol_requerido('ADMINISTRADOR')(vista)


def solo_emprendedor(vista):
    return rol_requerido('EMPRENDEDOR')(vista)
