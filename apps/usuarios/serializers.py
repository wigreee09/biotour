from django.conf import settings
from django.contrib.auth.password_validation import validate_password
from django.utils import timezone
from rest_framework import serializers

from .models import Usuario


def datos_sesion(usuario):
    """Datos que el frontend necesita para redirigir por rol (sección 3.3)."""
    vigente = settings.TERMINOS_VERSION_VIGENTE
    perfil = getattr(usuario, "perfil_emprendedor", None) if usuario.rol == "EMPRENDEDOR" else None
    if usuario.rol == "EMPRENDEDOR":
        requiere_terminos = not perfil or perfil.terminos_prestador_version != vigente
        requiere_calidad = not perfil or perfil.compromiso_calidad_aceptado_en is None
    else:
        requiere_terminos = usuario.rol == "VIAJERO" and usuario.terminos_version != vigente
        requiere_calidad = False
    return {
        "id": usuario.id,
        "nombre": usuario.nombre,
        "email": usuario.email,
        "telefono": usuario.telefono,
        # React conoce el rol del administrador como ADMIN.
        "rol": "ADMIN" if usuario.es_administrador else usuario.rol,
        "debe_cambiar_password": usuario.debe_cambiar_password,
        "requiere_aceptar_terminos": requiere_terminos,
        "requiere_compromiso_calidad": requiere_calidad,
        "terminos_version_vigente": vigente,
    }


class RegistroSerializer(serializers.Serializer):
    nombre = serializers.CharField(max_length=150)
    email = serializers.EmailField()
    telefono = serializers.CharField(max_length=20, required=False, allow_blank=True)
    password = serializers.CharField(write_only=True)
    password2 = serializers.CharField(write_only=True)
    declara_mayor_edad = serializers.BooleanField()
    acepta_terminos = serializers.BooleanField()
    acepta_privacidad = serializers.BooleanField()
    terminos_version = serializers.CharField()

    def validate_email(self, valor):
        valor = valor.strip().lower()
        if Usuario.objects.filter(email=valor).exists():
            raise serializers.ValidationError("Ya existe una cuenta con este correo.")
        return valor

    def validate(self, datos):
        errores = {}
        if not datos["declara_mayor_edad"]:
            errores["declara_mayor_edad"] = ["Debes declarar que eres mayor de 18 años."]
        if not datos["acepta_terminos"]:
            errores["acepta_terminos"] = ["Debes aceptar los Términos y condiciones."]
        if not datos["acepta_privacidad"]:
            errores["acepta_privacidad"] = ["Debes aceptar la Política de privacidad."]
        if datos["terminos_version"] != settings.TERMINOS_VERSION_VIGENTE:
            errores["terminos_version"] = ["La versión de los términos no está vigente."]
        if datos["password"] != datos["password2"]:
            errores["password2"] = ["Las contraseñas no coinciden."]
        else:
            try:
                validate_password(datos["password"],
                                  Usuario(email=datos["email"], nombre=datos["nombre"]))
            except Exception as exc:  # noqa: BLE001 – ValidationError de Django
                errores["password"] = list(getattr(exc, "messages", [str(exc)]))
        if errores:
            raise serializers.ValidationError(errores)
        return datos

    def create(self, datos):
        ahora = timezone.now()
        return Usuario.objects.create_user(
            email=datos["email"], password=datos["password"], nombre=datos["nombre"].strip(),
            telefono=datos.get("telefono", ""), rol=Usuario.Rol.VIAJERO,
            declara_mayor_edad=True, terminos_version=datos["terminos_version"],
            acepta_terminos=True, fecha_aceptacion_terminos=ahora, privacidad_aceptada_en=ahora)


class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)


class MeSerializer(serializers.ModelSerializer):
    class Meta:
        model = Usuario
        fields = ["nombre", "telefono"]


class CambiarPasswordSerializer(serializers.Serializer):
    actual = serializers.CharField(write_only=True)
    nueva = serializers.CharField(write_only=True)
    nueva2 = serializers.CharField(write_only=True)

    def validate(self, datos):
        usuario = self.context["request"].user
        if not usuario.check_password(datos["actual"]):
            raise serializers.ValidationError({"actual": ["La contraseña actual no es correcta."]})
        if datos["nueva"] != datos["nueva2"]:
            raise serializers.ValidationError({"nueva2": ["Las contraseñas no coinciden."]})
        try:
            validate_password(datos["nueva"], usuario)
        except Exception as exc:  # noqa: BLE001
            raise serializers.ValidationError({"nueva": list(exc.messages)})
        return datos
