"""Formularios de cuentas: registro del viajero e inicio de sesión."""
from django import forms
from django.conf import settings
from django.utils.translation import gettext_lazy as _
from django.contrib.auth import password_validation
from django.contrib.auth.forms import AuthenticationForm
from django.utils import timezone

from .models import Rol, Usuario

IDIOMAS = [('es', 'Español'), ('en', 'English'), ('pt', 'Português')]


class RegistroViajeroForm(forms.Form):
    nombre = forms.CharField(label=_('Nombre'), max_length=100)
    email = forms.EmailField(label=_('Correo'), max_length=150)
    password1 = forms.CharField(label=_('Contraseña'), widget=forms.PasswordInput(attrs={'autocomplete': 'new-password'}),
                                help_text=_('Mínimo 8 caracteres; no puede ser solo números ni muy común.'))
    password2 = forms.CharField(label=_('Repite la contraseña'),
                                widget=forms.PasswordInput(attrs={'autocomplete': 'new-password'}))
    idioma_preferido = forms.ChoiceField(label=_('Idioma'), choices=IDIOMAS, initial='es')
    acepta_terminos = forms.BooleanField(label=_('Soy mayor de 18 años y acepto los términos y condiciones y la '
                                                 'política de privacidad'))

    def clean_email(self):
        email = self.cleaned_data['email'].strip().lower()
        if Usuario.objects.filter(email=email).exists():
            raise forms.ValidationError(_('Ya existe una cuenta con este correo. Inicia sesión.'),
                                        code='cuenta_existente')
        return email

    def clean(self):
        datos = super().clean()
        p1, p2 = datos.get('password1'), datos.get('password2')
        if p1 and p2 and p1 != p2:
            self.add_error('password2', _('Las contraseñas no coinciden.'))
        if p1:
            usuario_temporal = Usuario(email=datos.get('email', ''), nombre=datos.get('nombre', ''))
            try:
                password_validation.validate_password(p1, usuario_temporal)
            except forms.ValidationError as error:
                self.add_error('password1', error)
        return datos

    def save(self):
        d = self.cleaned_data
        ahora = timezone.now()
        # Queda registrada también la versión de los términos: así no se piden otra vez al reservar.
        return Usuario.objects.create_user(
            email=d['email'], nombre=d['nombre'], password=d['password1'], rol=Rol.VIAJERO,
            idioma_preferido=d['idioma_preferido'], acepta_terminos=True,
            fecha_aceptacion_terminos=ahora, terminos_version=settings.TERMINOS_VERSION_VIGENTE,
            privacidad_aceptada_en=ahora, declara_mayor_edad=True, correo_verificado=False)


class CorreoForm(forms.Form):
    """Un solo campo: para pedir otra vez un correo o cambiar una contraseña olvidada."""
    email = forms.EmailField(label=_('Correo'), max_length=150,
                             widget=forms.EmailInput(attrs={'autocomplete': 'email'}))

    def clean_email(self):
        return self.cleaned_data['email'].strip().lower()


class IngresoForm(AuthenticationForm):
    """Inicio de sesión: el viajero debe haber confirmado su correo."""
    error_messages = {
        **AuthenticationForm.error_messages,
        'correo_no_verificado': _('Debes confirmar tu correo antes de ingresar. Revisa tu bandeja de entrada.'),
    }
    falta_confirmar = False  # la plantilla ofrece enviar de nuevo el correo

    def confirm_login_allowed(self, user):
        super().confirm_login_allowed(user)
        if user.rol == Rol.VIAJERO and not user.correo_verificado:
            self.falta_confirmar = True
            raise forms.ValidationError(self.error_messages['correo_no_verificado'], code='correo_no_verificado')
