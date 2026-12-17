"""Página a la que vuelve el viajero después de crear su cuenta o iniciar sesión (p. ej., la ficha que estaba viendo)."""
from django.utils.http import url_has_allowed_host_and_scheme


def siguiente_seguro(request):
    """La ruta interna pedida en ?next= (o en el formulario) si es segura; si no, cadena vacía."""
    valor = request.POST.get('next') or request.GET.get('next') or ''
    segura = valor.startswith('/') and url_has_allowed_host_and_scheme(
        valor, allowed_hosts={request.get_host()}, require_https=request.is_secure())
    return valor if segura else ''
