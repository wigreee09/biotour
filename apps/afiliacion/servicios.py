"""
Registro de solicitudes de afiliación (HU-02).

La solicitud queda PENDIENTE para que BioTour la revise en su panel (T08). No se cobra nada al postular:
al aprobarse comienza la prueba gratis del plan elegido y después el pago mensual es con Mercado Pago (T10).
"""
from django.conf import settings
from django.core.mail import send_mail
from django.db import transaction
from django.template.loader import render_to_string

from apps.cuentas.models import Rol, Usuario


def _correo(asunto, plantilla, destinatarios, contexto):
    if not destinatarios:
        return
    texto = render_to_string(plantilla, contexto)
    transaction.on_commit(lambda: send_mail(asunto, texto, settings.DEFAULT_FROM_EMAIL, destinatarios))


@transaction.atomic
def registrar_solicitud(formulario):
    solicitud = formulario.save()
    contexto = {'solicitud': solicitud,
                'enlace_panel': settings.SITIO_URL + f'/panel/solicitudes/{solicitud.pk}/'}
    _correo('Recibimos tu solicitud de afiliación a BioTour', 'correos/solicitud_recibida.txt',
            [solicitud.email_contacto], contexto)
    administradores = list(Usuario.objects.filter(rol=Rol.ADMINISTRADOR, activo=True, bloqueado=False)
                           .values_list('email', flat=True))
    _correo(f'Nueva solicitud de afiliación: {solicitud.nombre_emprendimiento}', 'correos/nueva_solicitud_admin.txt',
            administradores, contexto)
    return solicitud
