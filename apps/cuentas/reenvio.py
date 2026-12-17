"""
Enviar de nuevo los correos que la persona necesita para seguir: confirmar su cuenta, crear su contraseña o
corregir su solicitud de afiliación.

Solo se envía al correo registrado, nunca a otro. Hay un límite de repeticiones por correo para que nadie pueda
llenar una casilla ajena.
"""
import hashlib

from django.core.cache import cache

from apps.afiliacion.models import EstadoSolicitud, SolicitudAfiliacion
from apps.comun.correo import modo_prueba
from apps.panel.servicios import enviar_correo_resolucion, tiene_enlace_de_correccion

from .claves import cuenta_habilitada, enviar_correo_clave
from .models import Rol
from .verificacion import enlace_verificacion, enviar_correo_verificacion

ESPERA_SEGUNDOS = 60
MAXIMO_POR_HORA = 5


def puede_pedir(tipo, email):
    """False si ese correo se pidió hace menos de un minuto o ya llegó al máximo de la última hora."""
    clave = f'correo:{tipo}:{hashlib.sha256(email.encode()).hexdigest()[:32]}'
    if not cache.add(clave, 1, ESPERA_SEGUNDOS):
        return False
    cache.add(f'{clave}:hora', 0, 3600)
    return cache.incr(f'{clave}:hora') <= MAXIMO_POR_HORA


def reenviar_pendientes(email, siguiente=''):
    """
    Envía lo que esté pendiente para ese correo.

    Devuelve {'fallo': si algún correo no salió, 'enlace_prueba': enlace de confirmación o vacío}. El enlace solo
    se entrega en modo de prueba, donde los correos no llegan a ninguna casilla.
    """
    resultados, enlace = [], ''
    usuario = cuenta_habilitada(email)
    if usuario and not usuario.has_usable_password():
        resultados.append(enviar_correo_clave(usuario))
    elif usuario and usuario.rol == Rol.VIAJERO and not usuario.correo_verificado:
        resultados.append(enviar_correo_verificacion(usuario, siguiente))
        enlace = enlace_verificacion(usuario, siguiente) if modo_prueba() else ''
    for solicitud in SolicitudAfiliacion.objects.filter(email_contacto__iexact=email,
                                                        estado=EstadoSolicitud.OBSERVADA):
        if tiene_enlace_de_correccion(solicitud):
            resultados.append(enviar_correo_resolucion(solicitud))
    return {'fallo': False in resultados, 'enlace_prueba': enlace}
