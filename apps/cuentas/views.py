"""Vistas de cuentas: registro del viajero y verificación de su correo."""
from django.contrib import messages
from django.shortcuts import redirect, render
from django.utils.encoding import force_str
from django.utils.http import urlsafe_base64_decode
from django.utils.translation import gettext as _

from .forms import RegistroViajeroForm
from .models import Usuario
from .verificacion import enviar_correo_verificacion, token_verificacion


def registro(request):
    if request.user.is_authenticated:
        return redirect('portal:inicio')
    formulario = RegistroViajeroForm(request.POST or None)
    if request.method == 'POST' and formulario.is_valid():
        usuario = formulario.save()
        enviar_correo_verificacion(usuario)
        return render(request, 'cuentas/registro_enviado.html', {'email': usuario.email})
    return render(request, 'cuentas/registro.html', {'form': formulario})


def verificar_correo(request, uidb64, token):
    try:
        usuario = Usuario.objects.get(pk=force_str(urlsafe_base64_decode(uidb64)))
    except (Usuario.DoesNotExist, ValueError, TypeError, OverflowError):
        usuario = None
    if usuario is None or not token_verificacion.check_token(usuario, token):
        return render(request, 'cuentas/correo_verificado.html', {'valido': False}, status=410)
    usuario.correo_verificado = True
    usuario.save(update_fields=['correo_verificado'])
    messages.success(request, _('¡Listo! Tu correo quedó confirmado. Ya puedes iniciar sesión.'))
    return render(request, 'cuentas/correo_verificado.html', {'valido': True})
