"""Señales de cuentas: mensaje de bienvenida al iniciar sesión."""
from django.contrib import messages
from django.contrib.auth.signals import user_logged_in
from django.dispatch import receiver
from django.utils.translation import gettext as _


@receiver(user_logged_in)
def dar_bienvenida(sender, request, user, **kwargs):
    """Muestra un saludo con el nombre de la persona apenas ingresa."""
    if request is not None and hasattr(request, '_messages'):
        messages.success(request, _('¡Hola, %(nombre)s! Te damos la bienvenida a BioTour.') % {'nombre': user.nombre})
