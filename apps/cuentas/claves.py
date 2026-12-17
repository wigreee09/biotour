"""
Enlaces para crear o cambiar la contraseña.

Sirven una sola vez y vencen según PASSWORD_RESET_TIMEOUT (3 días por defecto). Los usan el emprendedor recién
aprobado, que todavía no tiene contraseña, y cualquier persona que la olvidó.
"""
from django.conf import settings
from django.contrib.auth.tokens import default_token_generator
from django.template.loader import render_to_string
from django.urls import reverse
from django.utils.encoding import force_bytes
from django.utils.http import urlsafe_base64_encode

from apps.comun.correo import enviar

from .models import Usuario


def enlace_clave(usuario):
    uid = urlsafe_base64_encode(force_bytes(usuario.pk))
    return settings.SITIO_URL + reverse('cuentas:crear_clave', args=[uid, default_token_generator.make_token(usuario)])


def enviar_correo_clave(usuario):
    """Devuelve True si el correo salió."""
    primera = not usuario.has_usable_password()
    texto = render_to_string('correos/clave.txt',
                             {'usuario': usuario, 'enlace': enlace_clave(usuario), 'primera': primera})
    asunto = 'Crea tu contraseña de BioTour' if primera else 'Cambia tu contraseña de BioTour'
    return enviar(asunto, texto, [usuario.email])


def cuenta_habilitada(email):
    """La cuenta de ese correo, si existe y puede iniciar sesión; si no, None."""
    usuario = Usuario.objects.filter(email=email).first()
    return usuario if usuario and usuario.is_active else None
