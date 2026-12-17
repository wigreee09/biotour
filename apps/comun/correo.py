"""
Envío de correos del sistema.

Un correo que no sale (servidor caído, clave vencida, sin internet) nunca deshace ni interrumpe lo que la
persona estaba haciendo: queda anotado en logs/biotour.log y quien llamó sabe que no salió, para avisar y
ofrecer enviarlo de nuevo.
"""
import logging

from django.conf import settings
from django.core.mail import send_mail
from django.db import transaction

registro = logging.getLogger('biotour.correo')
CONSOLA = 'django.core.mail.backends.console.EmailBackend'


def modo_prueba():
    """True si el sitio está en desarrollo y sin correo configurado: los mensajes solo salen en la terminal."""
    return settings.DEBUG and settings.EMAIL_BACKEND == CONSOLA


def enviar(asunto, texto, destinatarios):
    """Envía ahora. Devuelve True si el correo salió y False si no."""
    if not destinatarios:
        return False
    try:
        send_mail(asunto, texto, settings.DEFAULT_FROM_EMAIL, destinatarios)
    except Exception:  # noqa: BLE001 – cualquier falla del correo se anota, pero no interrumpe la operación
        registro.exception('No se pudo enviar el correo «%s»', asunto)
        return False
    return True


def enviar_al_confirmar(asunto, texto, destinatarios, al_terminar=None):
    """Envía cuando la transacción queda guardada. Si se indica, al_terminar recibe True o False."""
    def _enviar():
        salio = enviar(asunto, texto, destinatarios)
        if al_terminar:
            al_terminar(salio)
    transaction.on_commit(_enviar)
