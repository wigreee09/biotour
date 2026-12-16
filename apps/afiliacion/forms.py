"""Formulario público de afiliación de emprendedores (HU-02)."""
from django import forms

from apps.catalogos.models import Comuna
from apps.cuentas.validadores import normalizar_rut

from .models import EstadoSolicitud, Plan, SituacionTributaria, SolicitudAfiliacion


class SolicitudAfiliacionForm(forms.ModelForm):
    class Meta:
        model = SolicitudAfiliacion
        fields = ['plan', 'situacion_tributaria', 'tipo_persona', 'rut_solicitante', 'nombre_responsable',
                  'nombre_emprendimiento', 'categoria', 'comuna', 'direccion_exacta', 'telefono_privado',
                  'whatsapp', 'email_contacto', 'registro_sernatur', 'descripcion_propuesta',
                  'acepta_terminos', 'acepta_compromiso_calidad']
        labels = {
            'plan': 'Elige tu plan', 'situacion_tributaria': '¿Tienes inicio de actividades en el SII?',
            'tipo_persona': 'Postulas como', 'rut_solicitante': 'RUT (persona o empresa)',
            'nombre_responsable': 'Nombre del responsable', 'nombre_emprendimiento': 'Nombre del emprendimiento',
            'categoria': 'Categoría', 'comuna': 'Comuna', 'direccion_exacta': 'Dirección',
            'telefono_privado': 'Teléfono (no se publica)', 'whatsapp': 'WhatsApp para los viajeros',
            'email_contacto': 'Correo', 'registro_sernatur': 'N° de registro Sernatur (si tienes)',
            'descripcion_propuesta': 'Cuéntanos de tu emprendimiento',
            'acepta_terminos': 'Acepto los términos y condiciones y la política de privacidad',
            'acepta_compromiso_calidad': 'Me comprometo con los estándares de calidad de BioTour',
        }
        widgets = {
            'plan': forms.RadioSelect,
            'situacion_tributaria': forms.RadioSelect,
            'descripcion_propuesta': forms.Textarea(attrs={'rows': 4}),
            'rut_solicitante': forms.TextInput(attrs={'placeholder': '12.345.678-5'}),
            'telefono_privado': forms.TextInput(attrs={'placeholder': '+56 9 1234 5678'}),
            'whatsapp': forms.TextInput(attrs={'placeholder': '+56 9 1234 5678'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['plan'].queryset = Plan.objects.filter(activo=True)
        self.fields['plan'].empty_label = None
        self.fields['comuna'].queryset = Comuna.objects.filter(activa=True)
        # Sin la opción vacía "---------": el emprendedor debe elegir una de las tres situaciones.
        self.fields['situacion_tributaria'].choices = SituacionTributaria.choices
        self.fields['acepta_terminos'].required = True
        self.fields['acepta_compromiso_calidad'].required = True

    def clean_email_contacto(self):
        return self.cleaned_data['email_contacto'].strip().lower()

    def clean(self):
        datos = super().clean()
        situacion = datos.get('situacion_tributaria')
        # Sin inicio de actividades el perfil es informal y los viajeros contactan por WhatsApp.
        if situacion in (SituacionTributaria.SIN_INICIO, SituacionTributaria.EN_TRAMITE) and not datos.get('whatsapp'):
            self.add_error('whatsapp', 'Sin inicio de actividades, los viajeros te contactarán por WhatsApp: '
                                       'indica un número.')
        rut, correo = datos.get('rut_solicitante'), datos.get('email_contacto')
        en_curso = SolicitudAfiliacion.objects.filter(
            estado__in=[EstadoSolicitud.PENDIENTE, EstadoSolicitud.OBSERVADA, EstadoSolicitud.REENVIADA])
        if correo and en_curso.filter(email_contacto=correo).exists():
            self.add_error('email_contacto', 'Ya tienes una solicitud en revisión con este correo.')
        elif rut and any(normalizar_rut(s.rut_solicitante) == normalizar_rut(rut)
                         for s in en_curso.only('rut_solicitante')):
            self.add_error('rut_solicitante', 'Ya hay una solicitud en revisión con este RUT.')
        return datos
