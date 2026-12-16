"""Validaciones reutilizables (RUT chileno, teléfono, archivos subidos)."""
import re

from django.conf import settings
from django.core.exceptions import ValidationError


def normalizar_rut(rut: str) -> str:
    """Devuelve el RUT en formato 12345678-9 (sin puntos, con guion, DV en mayúscula)."""
    limpio = re.sub(r'[^0-9kK]', '', rut or '').upper()
    if len(limpio) < 2:
        return limpio
    return f'{limpio[:-1]}-{limpio[-1]}'


def digito_verificador(cuerpo: str) -> str:
    suma, factor = 0, 2
    for d in reversed(cuerpo):
        suma += int(d) * factor
        factor = 2 if factor == 7 else factor + 1
    resto = 11 - (suma % 11)
    return {11: '0', 10: 'K'}.get(resto, str(resto))


def validar_rut(valor: str):
    """Valida un RUT chileno con el algoritmo de módulo 11."""
    rut = normalizar_rut(valor)
    if not re.fullmatch(r'\d{7,8}-[\dK]', rut):
        raise ValidationError('El RUT debe tener el formato 12345678-9.')
    cuerpo, dv = rut.split('-')
    if digito_verificador(cuerpo) != dv:
        raise ValidationError('El RUT no es válido (el dígito verificador no coincide).')


def validar_telefono_chile(valor: str):
    """Acepta +56 9 1234 5678 (con o sin espacios)."""
    if not re.fullmatch(r'\+?56\s?9\s?\d{4}\s?\d{4}', (valor or '').strip()):
        raise ValidationError('Ingresa un celular chileno con el formato +56 9 1234 5678.')


EXT_FOTO = {'.jpg', '.jpeg', '.png', '.webp'}
EXT_VIDEO = {'.mp4', '.webm'}
EXT_DOCUMENTO = {'.pdf', '.jpg', '.jpeg', '.png'}


def _validar_archivo(archivo, extensiones, max_mb, nombre):
    import os
    ext = os.path.splitext(archivo.name)[1].lower()
    if ext not in extensiones:
        raise ValidationError(f'{nombre}: formato no permitido. Usa {", ".join(sorted(extensiones))}.')
    if archivo.size > max_mb * 1024 * 1024:
        raise ValidationError(f'{nombre}: el archivo supera los {max_mb} MB.')


def validar_foto(archivo):
    _validar_archivo(archivo, EXT_FOTO, settings.MAX_FOTO_MB, 'Foto')


def validar_video(archivo):
    _validar_archivo(archivo, EXT_VIDEO, settings.MAX_VIDEO_MB, 'Video')


def validar_documento(archivo):
    _validar_archivo(archivo, EXT_DOCUMENTO, settings.MAX_DOCUMENTO_MB, 'Documento')
