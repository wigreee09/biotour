"""
Corrección de una solicitud observada mediante enlace de un solo uso (HU-08, CC-10).

El emprendedor solo puede modificar los campos que BioTour marcó como observados.
Al reenviar, el enlace queda usado, la solicitud vuelve a la lista de BioTour como REENVIADA
y se envían dos correos automáticos: confirmación al emprendedor y aviso a los administradores.
"""
from django import forms
from django.conf import settings
from django.core.mail import send_mail
from django.db import transaction
from django.template.loader import render_to_string

from apps.cuentas.models import Rol, Usuario

from .models import EnlaceCorreccion, EstadoSolicitud, SolicitudAfiliacion


def formulario_correccion(campos):
    """Crea un formulario solo con los campos observados."""
    class FormularioCorreccion(forms.ModelForm):
        class Meta:
            model = SolicitudAfiliacion
            fields = campos
            widgets = {'descripcion_propuesta': forms.Textarea(attrs={'rows': 4})}

        def __init__(self, *args, **kwargs):
            super().__init__(*args, **kwargs)
            # Todo campo observado es obligatorio, salvo los que también son opcionales al postular.
            for campo in self.fields.values():
                campo.required = True
            if 'whatsapp' in self.fields:
                self.fields['whatsapp'].required = False
            if 'registro_sernatur' in self.fields:
                self.fields['registro_sernatur'].required = False
            if 'descripcion_propuesta' in self.fields:
                self.fields['descripcion_propuesta'].required = False

    return FormularioCorreccion


def obtener_enlace_valido(token):
    """Devuelve el enlace si se puede usar; si no, None."""
    enlace = (EnlaceCorreccion.objects.select_related('solicitud')
              .filter(token=str(token)).first())
    if enlace is None or not enlace.es_valido:
        return None
    if enlace.solicitud.estado != EstadoSolicitud.OBSERVADA:
        return None
    return enlace


def _correo(asunto, plantilla, destinatarios, contexto):
    if not destinatarios:
        return
    texto = render_to_string(plantilla, contexto)
    transaction.on_commit(lambda: send_mail(asunto, texto, settings.DEFAULT_FROM_EMAIL, destinatarios))


@transaction.atomic
def reenviar_solicitud(token, formulario):
    """Guarda la corrección. Bloquea el enlace para que no se pueda usar dos veces al mismo tiempo."""
    enlace = EnlaceCorreccion.objects.select_for_update().get(token=str(token))
    if not enlace.es_valido:
        raise ValueError('Este enlace ya fue usado.')
    solicitud = formulario.save(commit=False)
    corregidos = list(formulario.fields)
    solicitud.estado = EstadoSolicitud.REENVIADA
    solicitud.campos_observados = []
    solicitud.save()
    enlace.marcar_usado()

    contexto = {'solicitud': solicitud, 'corregidos': [formulario.fields[c].label for c in corregidos]}
    _correo('Recibimos tu corrección', 'correos/correccion_recibida.txt', [solicitud.email_contacto], contexto)
    administradores = list(Usuario.objects.filter(rol=Rol.ADMINISTRADOR, activo=True, bloqueado=False)
                           .values_list('email', flat=True))
    contexto['enlace_panel'] = settings.SITIO_URL + f'/panel/solicitudes/{solicitud.pk}/'
    _correo(f'Solicitud corregida: {solicitud.nombre_emprendimiento}', 'correos/correccion_aviso_admin.txt',
            administradores, contexto)
    return solicitud
