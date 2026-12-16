"""Configuración de las pruebas con pytest: la misma del proyecto, sin depender de las claves del .env."""
from cryptography.fernet import Fernet

from .settings import *  # noqa: F401,F403

FERNET_KEY = Fernet.generate_key().decode()
DEMO_PASSWORD = 'Clave.Demo.123'
USE_OBJECT_STORAGE = False
SECURE_SSL_REDIRECT = False
PASARELA_PAGO = 'SIMULADA'
