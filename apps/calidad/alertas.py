"""
Alerta de baja calificación (CC-12).

Cuando un emprendimiento con al menos MIN_RESENAS reseñas publicadas queda con un promedio menor
a UMBRAL, se abre un seguimiento de calidad con DIAS_PARA_MEJORAR días de plazo y se avisa por correo
a BioTour y al emprendedor. Si el promedio vuelve a subir, el seguimiento se marca como recuperado.
"""
from datetime import timedelta
from decimal import Decimal

from django.conf import settings
from django.core.mail import send_mail
from django.db import transaction
from django.template.loader import render_to_string
from django.utils import timezone

from apps.calificaciones.services import promedio_visible
from apps.cuentas.models import Rol, Usuario

from .models import EstadoSeguimiento, SeguimientoCalidad

UMBRAL = Decimal('3.0')
MIN_RESENAS = 5  # CC-12: al menos 5 evaluaciones publicadas
DIAS_PARA_MEJORAR = 30


def seguimiento_abierto(emprendimiento):
    return emprendimiento.seguimientos.filter(estado=EstadoSeguimiento.EN_SEGUIMIENTO).first()


def revisar_calificacion(emprendimiento):
    """Se llama cada vez que cambia el promedio del emprendimiento. Devuelve el seguimiento creado o None."""
    promedio = promedio_visible(emprendimiento.calificacion_promedio)
    abierto = seguimiento_abierto(emprendimiento)
    if promedio is None or emprendimiento.total_resenas < MIN_RESENAS:
        return None
    if promedio < UMBRAL and abierto is None:
        hoy = timezone.localdate()
        seguimiento = SeguimientoCalidad.objects.create(
            emprendimiento=emprendimiento, calificacion_detectada=promedio, fecha_inicio=hoy,
            fecha_limite=hoy + timedelta(days=DIAS_PARA_MEJORAR))
        _avisar(emprendimiento, seguimiento)
        return seguimiento
    if promedio >= UMBRAL and abierto is not None:
        abierto.estado = EstadoSeguimiento.RECUPERADO
        abierto.observacion = f'Promedio recuperado a {promedio}.'
        abierto.save(update_fields=['estado', 'observacion'])
    return None


def _avisar(emprendimiento, seguimiento):
    contexto = {'e': emprendimiento, 's': seguimiento, 'umbral': UMBRAL,
                'enlace_panel': settings.SITIO_URL + '/panel/calidad/'}
    texto = render_to_string('correos/alerta_baja_calificacion.txt', contexto)
    admins = list(Usuario.objects.filter(rol=Rol.ADMINISTRADOR, activo=True, bloqueado=False)
                  .values_list('email', flat=True))
    destinos = admins + [emprendimiento.emprendedor.email]
    transaction.on_commit(lambda: send_mail(f'Alerta de calidad: {emprendimiento.nombre}', texto,
                                            settings.DEFAULT_FROM_EMAIL, destinos))
