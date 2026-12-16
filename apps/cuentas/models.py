"""Modelos del módulo Cuentas: un solo usuario para todo el sistema (Portal y Reservas)."""
from django.contrib.auth.base_user import AbstractBaseUser, BaseUserManager
from django.db import models
from django.db.models import Q
from django.utils import timezone


class Rol(models.TextChoices):
    ADMINISTRADOR = 'ADMINISTRADOR', 'Administrador de BioTour'
    EMPRENDEDOR = 'EMPRENDEDOR', 'Emprendedor'
    VIAJERO = 'VIAJERO', 'Viajero'


Rol.ADMIN = Rol.ADMINISTRADOR  # nombre que usa el módulo de Reservas para el mismo rol


class UsuarioManager(BaseUserManager):
    use_in_migrations = True

    def _crear(self, email, nombre, password, **extra):
        if not email:
            raise ValueError('El correo es obligatorio')
        usuario = self.model(email=self.normalize_email(email).lower(), nombre=nombre, **extra)
        if password:
            usuario.set_password(password)      # se guarda cifrada con Argon2
        else:
            usuario.set_unusable_password()     # por ejemplo, cuentas creadas con Google
        usuario.save(using=self._db)
        return usuario

    # El Portal llama create_user(email, nombre, password) y Reservas create_user(email, password, nombre=...).
    def create_user(self, email, *args, **extra):
        if args and 'nombre' in extra:
            extra['password'] = args[0]
        else:
            extra.update(zip(('nombre', 'password'), args))
        extra.setdefault('rol', Rol.VIAJERO)
        return self._crear(email, extra.pop('nombre'), extra.pop('password', None), **extra)

    def create_superuser(self, email, *args, **extra):
        if len(args) == 1 and 'password' not in extra:
            extra['password'] = args[0]
        else:
            extra.update(zip(('nombre', 'password'), args))
        extra.update(rol=Rol.ADMINISTRADOR, correo_verificado=True, acepta_terminos=True)
        return self._crear(email, extra.pop('nombre', 'Administrador'), extra.pop('password', None), **extra)


class Usuario(AbstractBaseUser):
    Rol = Rol

    id_usuario = models.AutoField(primary_key=True)
    password = models.CharField('contraseña cifrada', max_length=255, db_column='password_hash')
    nombre = models.CharField(max_length=150)
    email = models.EmailField('correo', max_length=150, unique=True)
    google_id = models.CharField(max_length=100, unique=True, null=True, blank=True)
    rol = models.CharField(max_length=15, choices=Rol.choices, default=Rol.VIAJERO, db_index=True)
    correo_verificado = models.BooleanField(default=False)
    idioma_preferido = models.CharField(max_length=2, default='es')
    acepta_terminos = models.BooleanField(default=False)
    fecha_aceptacion_terminos = models.DateTimeField(null=True, blank=True)
    bloqueado = models.BooleanField(default=False)
    motivo_bloqueo = models.CharField(max_length=200, null=True, blank=True)
    activo = models.BooleanField(default=True)
    fecha_creacion = models.DateTimeField(default=timezone.now)

    # Datos que usa el módulo de Reservas
    telefono = models.CharField(max_length=20, blank=True)
    declara_mayor_edad = models.BooleanField(default=False)
    terminos_version = models.CharField(max_length=10, blank=True,
                                        help_text='Versión de los términos de Reservas que aceptó')
    privacidad_aceptada_en = models.DateTimeField(null=True, blank=True)
    debe_cambiar_password = models.BooleanField(default=False)
    bloqueado_en = models.DateTimeField(null=True, blank=True)
    ultimo_acceso = models.DateTimeField(null=True, blank=True)
    eliminado_en = models.DateTimeField(null=True, blank=True)

    objects = UsuarioManager()

    USERNAME_FIELD = 'email'
    EMAIL_FIELD = 'email'
    REQUIRED_FIELDS = ['nombre']

    class Meta:
        db_table = 'usuario'
        verbose_name = 'usuario'
        verbose_name_plural = 'usuarios'
        constraints = [
            models.CheckConstraint(condition=Q(rol__in=Rol.values), name='chk_usuario_rol'),
            models.CheckConstraint(condition=Q(idioma_preferido__in=['es', 'en', 'pt']), name='chk_usuario_idioma'),
        ]

    def __str__(self):
        return f'{self.nombre} <{self.email}>'

    @property
    def id(self):
        return self.pk

    # Un usuario bloqueado, desactivado o eliminado no puede iniciar sesión.
    @property
    def is_active(self):
        return self.activo and not self.bloqueado and self.eliminado_en is None

    @property
    def es_administrador(self):
        return self.rol == Rol.ADMINISTRADOR

    @property
    def es_emprendedor(self):
        return self.rol == Rol.EMPRENDEDOR

    @property
    def es_viajero(self):
        return self.rol == Rol.VIAJERO

    # Permisos mínimos que pide el sitio de administración de Django.
    @property
    def is_staff(self):
        return self.es_administrador

    @property
    def is_superuser(self):
        return self.es_administrador

    def has_perm(self, perm, obj=None):
        return self.is_active and self.es_administrador

    def has_module_perms(self, app_label):
        return self.is_active and self.es_administrador
