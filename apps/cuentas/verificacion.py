"""
Verificación del correo del viajero (HU-07).

El enlace va firmado con un token que cambia apenas el correo queda verificado,
por lo que sirve una sola vez. Vence según PASSWORD_RESET_TIMEOUT (3 días por defecto).
"""
from django.conf import settings
from django.contrib.auth.tokens import PasswordResetTokenGenerator
from django.core.mail import send_mail
from django.template.loader import render_to_string
from django.urls import reverse
from django.utils.encoding import force_bytes
from django.utils.http import urlsafe_base64_encode


class GeneradorTokenVerificacion(PasswordResetTokenGenerator):
    key_salt = 'biotour.cuentas.verificacion_correo'

    def _make_hash_value(self, user, timestamp):
        return f'{user.pk}{user.email}{user.correo_verificado}{timestamp}'


token_verificacion = GeneradorTokenVerificacion()


def enlace_verificacion(usuario):
    uid = urlsafe_base64_encode(force_bytes(usuario.pk))
    token = token_verificacion.make_token(usuario)
    return settings.SITIO_URL + reverse('cuentas:verificar_correo', args=[uid, token])


def enviar_correo_verificacion(usuario):
    texto = render_to_string('correos/verificar_correo.txt',
                             {'usuario': usuario, 'enlace': enlace_verificacion(usuario)})
    send_mail('Confirma tu correo en BioTour', texto, settings.DEFAULT_FROM_EMAIL, [usuario.email])
