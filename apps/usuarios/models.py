"""Perfil del prestador turístico. El usuario es el único del sistema: apps.cuentas.Usuario."""
from django.db import models

from apps.comun.cifrado import CampoCifrado
from apps.cuentas.models import Usuario

__all__ = ["PerfilEmprendedor", "Usuario"]


class PerfilEmprendedor(models.Model):
    """Datos del prestador turístico (sección 7.2). Uno por usuario EMPRENDEDOR.

    Contacto y datos bancarios se muestran al viajero SOLO con reserva ACEPTADA
    (T&C viajeros 5). Los datos bancarios se guardan cifrados y su cambio requiere
    aprobación de BioTour (solicitudes_cambio tipo "datos_bancarios").
    """

    class TipoCuenta(models.TextChoices):
        CORRIENTE = "CORRIENTE", "Cuenta corriente"
        VISTA = "VISTA", "Cuenta vista / RUT"
        AHORRO = "AHORRO", "Cuenta de ahorro"

    usuario = models.OneToOneField(
        Usuario, on_delete=models.CASCADE, related_name="perfil_emprendedor",
        limit_choices_to={"rol": Usuario.Rol.EMPRENDEDOR},
    )
    razon_social = models.CharField("razón social o nombre legal", max_length=200)
    rut = models.CharField(max_length=12, blank=True)
    registro_sernatur = models.CharField(max_length=60, blank=True)

    telefono_contacto = models.CharField(max_length=20)
    correo_contacto = models.EmailField()

    banco = CampoCifrado(blank=True)
    tipo_cuenta = CampoCifrado(blank=True)
    numero_cuenta = CampoCifrado(blank=True)
    titular = CampoCifrado(blank=True)
    rut_titular = CampoCifrado(blank=True)

    terminos_prestador_version = models.CharField(max_length=10, blank=True)
    terminos_prestador_aceptados_en = models.DateTimeField(null=True, blank=True)
    compromiso_calidad_aceptado_en = models.DateTimeField(null=True, blank=True)

    creado_en = models.DateTimeField(auto_now_add=True)
    actualizado_en = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "perfil_emprendedor"
        verbose_name = "perfil de emprendedor"
        verbose_name_plural = "perfiles de emprendedor"

    def __str__(self):
        return self.razon_social
