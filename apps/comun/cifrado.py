"""Cifrado de campos sensibles (sección 12.4): datos bancarios y tokens de Google.

Se usa Fernet (AES-128 + HMAC) con la clave FERNET_KEY del .env. En la base solo
queda el texto cifrado; el modelo entrega el texto plano al leerlo.
"""
from cryptography.fernet import Fernet, InvalidToken
from django.conf import settings
from django.core.exceptions import ImproperlyConfigured
from django.db import models


def _fernet():
    clave = settings.FERNET_KEY
    if not clave:
        raise ImproperlyConfigured("Falta FERNET_KEY en el .env (ver .env.example).")
    return Fernet(clave.encode() if isinstance(clave, str) else clave)


def cifrar(texto):
    if texto in (None, ""):
        return texto
    return _fernet().encrypt(str(texto).encode()).decode()


def descifrar(token):
    if token in (None, ""):
        return token
    try:
        return _fernet().decrypt(token.encode()).decode()
    except InvalidToken:
        # Nunca se expone el contenido si la clave cambió o el dato fue alterado.
        return ""


class CampoCifrado(models.TextField):
    """TextField que se guarda cifrado y se lee descifrado."""

    description = "Texto cifrado con Fernet"

    def from_db_value(self, value, expression, connection):
        return descifrar(value)

    def get_prep_value(self, value):
        value = super().get_prep_value(value)
        return cifrar(value)
