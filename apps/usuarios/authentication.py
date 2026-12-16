"""JWT que revisa el bloqueo en CADA petición (sección 3.4, CP-15).

Los tokens que entrega el puente (auth/desde-sesion/) llevan la huella de la sesión del Portal: solo sirven
mientras esa sesión siga abierta. Así, cerrar sesión en el Portal también cierra Reservas.
"""
from django.utils.crypto import constant_time_compare, salted_hmac
from rest_framework.exceptions import AuthenticationFailed
from rest_framework_simplejwt.authentication import JWTAuthentication


CLAIM_SESION = "sesion"


def huella_sesion(request):
    sesion = getattr(request, "session", None)
    clave = sesion.session_key if sesion is not None else None
    return salted_hmac("biotour.reservas.puente", clave).hexdigest() if clave else ""


class JWTConBloqueo(JWTAuthentication):
    def authenticate(self, request):
        resultado = super().authenticate(request)
        if resultado is None:
            return None
        usuario, token = resultado
        esperada = token.get(CLAIM_SESION)
        if esperada:
            del_portal = getattr(request._request, "user", None)
            if (getattr(del_portal, "pk", None) != usuario.pk
                    or not constant_time_compare(esperada, huella_sesion(request._request))):
                raise AuthenticationFailed("Tu sesión se cerró.", code="sesion_cerrada")
        return usuario, token

    def get_user(self, validated_token):
        usuario = super().get_user(validated_token)
        if usuario.bloqueado or usuario.eliminado_en:
            raise AuthenticationFailed("Tu cuenta no está habilitada.", code="cuenta_bloqueada")
        return usuario
