"""Vistas de cuentas: registro del viajero, verificación de su correo, reenvíos y contraseña olvidada."""
from django.contrib import messages
from django.contrib.auth.views import PasswordResetConfirmView
from django.shortcuts import redirect, render
from django.urls import reverse_lazy
from django.utils.encoding import force_str
from django.utils.http import urlsafe_base64_decode
from django.utils.translation import gettext as _

from apps.comun.correo import modo_prueba

from .claves import cuenta_habilitada, enviar_correo_clave
from .forms import CorreoForm, RegistroViajeroForm
from .models import Usuario
from .reenvio import puede_pedir, reenviar_pendientes
from .siguiente import siguiente_seguro
from .verificacion import enlace_verificacion, enviar_correo_verificacion, token_verificacion


def registro(request):
    if request.user.is_authenticated:
        return redirect('portal:inicio')
    formulario = RegistroViajeroForm(request.POST or None)
    siguiente = siguiente_seguro(request)
    if request.method == 'POST' and formulario.is_valid():
        usuario = formulario.save()
        salio = enviar_correo_verificacion(usuario, siguiente)
        prueba = modo_prueba()
        return render(request, 'cuentas/registro_enviado.html', {
            'email': usuario.email, 'next': siguiente, 'fallo': not salio, 'modo_prueba': prueba,
            'enlace_prueba': enlace_verificacion(usuario, siguiente) if prueba else ''})
    return render(request, 'cuentas/registro.html', {
        'form': formulario, 'next': siguiente,
        'cuenta_existente': formulario.is_bound and formulario.has_error('email', 'cuenta_existente')})


def verificar_correo(request, uidb64, token):
    try:
        usuario = Usuario.objects.get(pk=force_str(urlsafe_base64_decode(uidb64)))
    except (Usuario.DoesNotExist, ValueError, TypeError, OverflowError):
        usuario = None
    siguiente = siguiente_seguro(request)
    if usuario is None or not token_verificacion.check_token(usuario, token):
        return render(request, 'cuentas/correo_verificado.html', {'valido': False, 'next': siguiente}, status=410)
    usuario.correo_verificado = True
    usuario.save(update_fields=['correo_verificado'])
    messages.success(request, _('¡Listo! Tu correo quedó confirmado. Ya puedes iniciar sesión.'))
    return render(request, 'cuentas/correo_verificado.html', {'valido': True, 'next': siguiente})


def reenviar_correo(request):
    """Envía de nuevo lo que esté pendiente para un correo: confirmar la cuenta, crear la clave o corregir."""
    formulario = CorreoForm(request.POST or None)
    contexto = {'form': formulario, 'next': siguiente_seguro(request), 'modo_prueba': modo_prueba()}
    if request.method == 'POST' and formulario.is_valid():
        email = formulario.cleaned_data['email']
        if puede_pedir('reenvio', email):
            contexto.update(reenviar_pendientes(email, contexto['next']), enviado=True)
        else:
            contexto['espera'] = True
    return render(request, 'cuentas/reenviar_correo.html', contexto)


def olvide_clave(request):
    """Envía un enlace para elegir una contraseña nueva. No revela si el correo tiene cuenta."""
    formulario = CorreoForm(request.POST or None)
    contexto = {'form': formulario, 'modo_prueba': modo_prueba()}
    if request.method == 'POST' and formulario.is_valid():
        email = formulario.cleaned_data['email']
        if puede_pedir('clave', email):
            usuario = cuenta_habilitada(email)
            contexto.update(enviado=True, fallo=bool(usuario) and not enviar_correo_clave(usuario))
        else:
            contexto['espera'] = True
    return render(request, 'cuentas/olvide_clave.html', contexto)


class CrearClaveView(PasswordResetConfirmView):
    """Crear la primera contraseña (emprendedor aprobado) o cambiar una olvidada, desde el enlace del correo."""
    template_name = 'cuentas/crear_clave.html'
    success_url = reverse_lazy('cuentas:clave_creada')

    def get_context_data(self, **kwargs):
        return super().get_context_data(
            primera=self.validlink and not self.user.has_usable_password(), **kwargs)

    def form_valid(self, form):
        # Abrir el enlace demuestra que el correo es suyo: también queda confirmado.
        form.user.correo_verificado = True
        form.user.debe_cambiar_password = False
        return super().form_valid(form)
