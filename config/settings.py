"""
Configuración única de BioTour: Portal Público y Gestión + Reservas.

Los datos sensibles (contraseñas, claves de servicios externos) NO se escriben aquí:
se leen desde el archivo .env, que no se sube a GitHub (ver .env.example).
"""
import os
from datetime import timedelta
from pathlib import Path

from django.core.exceptions import ImproperlyConfigured
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / '.env')


def env(nombre, defecto=''):
    """Valor del .env; si la variable falta o está vacía, se usa el valor por defecto."""
    return os.getenv(nombre) or defecto


def env_bool(nombre, defecto=False):
    return env(nombre, str(defecto)).strip().lower() in ('1', 'true', 'si', 'sí', 'yes')


# ---------------------------------------------------------------- Seguridad
CLAVE_DESARROLLO = 'solo-para-desarrollo-cambiar-en-produccion'
SECRET_KEY = env('DJANGO_SECRET_KEY', CLAVE_DESARROLLO)
DEBUG = env_bool('DJANGO_DEBUG', True)
if not DEBUG and SECRET_KEY == CLAVE_DESARROLLO:
    raise ImproperlyConfigured('Falta DJANGO_SECRET_KEY en el .env: es obligatoria con DJANGO_DEBUG=0.')
ALLOWED_HOSTS = [h.strip() for h in env('DJANGO_ALLOWED_HOSTS', '127.0.0.1,localhost').split(',') if h.strip()]
CSRF_TRUSTED_ORIGINS = [o.strip() for o in env('DJANGO_CSRF_TRUSTED_ORIGINS', '').split(',') if o.strip()]

# ---------------------------------------------------------------- Aplicaciones
INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'django.contrib.humanize',
    'rest_framework',
    'rest_framework_simplejwt.token_blacklist',
    'corsheaders',
    'django_filters',
    'drf_spectacular',
    # Portal Público y Gestión
    'apps.cuentas',
    'apps.catalogos',
    'apps.afiliacion',
    'apps.emprendimientos',
    'apps.membresias',
    'apps.contenido',
    'apps.calidad',
    'apps.avisos',
    'apps.estadisticas',
    'apps.portal',
    'apps.panel',
    'apps.api',
    # Reservas (viajero y Espacio Emprendedor)
    'apps.comun',
    'apps.usuarios',
    'apps.catalogo',
    'apps.reservas',
    'apps.emprendedor',
    'apps.calificaciones',
    'apps.integraciones',
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    # WhiteNoise entrega los estilos e imágenes del sitio cuando DEBUG está desactivado (producción).
    'whitenoise.middleware.WhiteNoiseMiddleware',
    'corsheaders.middleware.CorsMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.locale.LocaleMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'config.urls'
WSGI_APPLICATION = 'config.wsgi.application'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [BASE_DIR / 'templates'],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

# ---------------------------------------------------------------- Base de datos única (MariaDB 10.11, utf8mb4)
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.mysql',
        'NAME': env('DB_NAME', 'biotour'),
        'USER': env('DB_USER', 'root'),
        'PASSWORD': env('DB_PASSWORD', ''),
        'HOST': env('DB_HOST', '127.0.0.1'),
        'PORT': env('DB_PORT', '3307'),
        'OPTIONS': {
            'charset': 'utf8mb4',
            'init_command': "SET sql_mode='STRICT_TRANS_TABLES'",
        },
        'TEST': {'CHARSET': 'utf8mb4', 'COLLATION': 'utf8mb4_unicode_ci'},
    }
}
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

# ---------------------------------------------------------------- Autenticación
AUTH_USER_MODEL = 'cuentas.Usuario'
LOGIN_URL = 'cuentas:login'
LOGIN_REDIRECT_URL = 'portal:inicio'
LOGOUT_REDIRECT_URL = 'portal:inicio'

# Argon2 es el algoritmo recomendado por OWASP para guardar contraseñas.
PASSWORD_HASHERS = [
    'django.contrib.auth.hashers.Argon2PasswordHasher',
    'django.contrib.auth.hashers.PBKDF2PasswordHasher',
]

AUTH_PASSWORD_VALIDATORS = [
    {'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'},
    {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator', 'OPTIONS': {'min_length': 8}},
    {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator'},
    {'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator'},
]

# ---------------------------------------------------------------- Cookies y cabeceras de seguridad
SESSION_COOKIE_HTTPONLY = True
SESSION_COOKIE_AGE = 60 * 60 * 8          # la sesión dura 8 horas
CSRF_COOKIE_HTTPONLY = True
X_FRAME_OPTIONS = 'DENY'
SECURE_CONTENT_TYPE_NOSNIFF = True
SECURE_REFERRER_POLICY = 'same-origin'
if not DEBUG:
    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True
    SECURE_SSL_REDIRECT = env_bool('DJANGO_SSL_REDIRECT', True)
    SECURE_HSTS_SECONDS = 60 * 60 * 24 * 30

# ---------------------------------------------------------------- Idioma y zona horaria
LANGUAGE_CODE = 'es'
LANGUAGES = [('es', 'Español'), ('en', 'English'), ('pt', 'Português')]
LOCALE_PATHS = [BASE_DIR / 'locale']
TIME_ZONE = 'America/Santiago'
USE_I18N = True
USE_TZ = True

# ---------------------------------------------------------------- Archivos estáticos y almacenamiento de objetos
STATIC_URL = 'static/'
STATICFILES_DIRS = [BASE_DIR / 'static']
# React de Reservas ya compilado (npm run build): Django lo entrega en /app/ y sus archivos en /static/app/.
REACT_DIST = BASE_DIR / 'frontend' / 'dist'
if REACT_DIST.exists():
    STATICFILES_DIRS.append(('app', REACT_DIST))
STATIC_ROOT = BASE_DIR / 'staticfiles'
MEDIA_URL = '/media/'
MEDIA_ROOT = BASE_DIR / 'media'

# Fotos, videos y documentos (datos no estructurados).
# Sin credenciales se guardan en la carpeta media/ (desarrollo).
# Con USE_OBJECT_STORAGE=1 se guardan en un almacenamiento de objetos compatible con S3 (Backblaze B2).
USE_OBJECT_STORAGE = env_bool('USE_OBJECT_STORAGE', False)
STORAGES = {
    'default': {'BACKEND': 'django.core.files.storage.FileSystemStorage'},
    'staticfiles': {'BACKEND': 'django.contrib.staticfiles.storage.StaticFilesStorage'},
}
if not DEBUG:
    # En producción los archivos estáticos se sirven comprimidos (gzip) con WhiteNoise.
    STORAGES['staticfiles'] = {'BACKEND': 'whitenoise.storage.CompressedStaticFilesStorage'}
if USE_OBJECT_STORAGE:
    STORAGES['default'] = {
        'BACKEND': 'storages.backends.s3.S3Storage',
        'OPTIONS': {
            'bucket_name': env('OBJECT_STORAGE_BUCKET'),
            'endpoint_url': env('OBJECT_STORAGE_ENDPOINT'),
            'access_key': env('OBJECT_STORAGE_ACCESS_KEY'),
            'secret_key': env('OBJECT_STORAGE_SECRET_KEY'),
            'region_name': env('OBJECT_STORAGE_REGION', 'auto'),
            'custom_domain': env('OBJECT_STORAGE_PUBLIC_DOMAIN') or None,
            'file_overwrite': False,
            'default_acl': None,
            # Bucket privado: el portal muestra cada archivo con un enlace firmado que vence en 1 hora.
            'querystring_auth': env_bool('OBJECT_STORAGE_PRIVADO', True),
            'querystring_expire': 3600,
        },
    }

# Límite de tamaño de archivos subidos (validado también en los formularios)
MAX_FOTO_MB = 5
MAX_VIDEO_MB = 50
MAX_DOCUMENTO_MB = 5
DATA_UPLOAD_MAX_MEMORY_SIZE = 10 * 1024 * 1024

# ---------------------------------------------------------------- Correo
EMAIL_BACKEND = env('EMAIL_BACKEND', 'django.core.mail.backends.console.EmailBackend')
EMAIL_HOST = env('EMAIL_HOST', '')
EMAIL_PORT = int(env('EMAIL_PORT', '587'))
EMAIL_HOST_USER = env('EMAIL_HOST_USER', '')
EMAIL_HOST_PASSWORD = env('EMAIL_HOST_PASSWORD', '')
EMAIL_USE_TLS = env_bool('EMAIL_USE_TLS', True)
EMAIL_TIMEOUT = 10  # segundos: si el servidor de correo no responde, la página no se queda esperando
DEFAULT_FROM_EMAIL = env('DEFAULT_FROM_EMAIL', 'BioTour <no-responder@biotour.cl>')

# ---------------------------------------------------------------- Pasarela de pago (membresías)
PASARELA_PAGO = env('PASARELA_PAGO', 'SIMULADA')   # SIMULADA, MERCADO_PAGO_TEST o MERCADO_PAGO
MERCADOPAGO_ACCESS_TOKEN = env('MERCADOPAGO_ACCESS_TOKEN', '')
# Mercado Pago de PRUEBA (Orders API), según la guía de integración del docente.
MP_ACCESS_TOKEN = env('MP_ACCESS_TOKEN')
MP_TEST_USER_ID = env('MP_TEST_USER_ID')
MP_WEBHOOK_SECRET = env('MP_WEBHOOK_SECRET')
SITIO_URL = env('SITIO_URL', 'http://127.0.0.1:8000')

# ---------------------------------------------------------------- Integración con el módulo de Reservas
RESERVAS_API_TOKEN = env('RESERVAS_API_TOKEN', '')

# Valores generales: los de Reservas (/api/reservas/v1/). La API del portal (/api/v1/) define los suyos en
# apps/api/vista.py para seguir respondiendo igual que antes de la unión.
REST_FRAMEWORK = {
    'DEFAULT_AUTHENTICATION_CLASSES': ('apps.usuarios.authentication.JWTConBloqueo',),
    'DEFAULT_PERMISSION_CLASSES': ('rest_framework.permissions.IsAuthenticated',),
    'DEFAULT_FILTER_BACKENDS': (
        'django_filters.rest_framework.DjangoFilterBackend',
        'rest_framework.filters.OrderingFilter',
    ),
    'DEFAULT_PAGINATION_CLASS': 'rest_framework.pagination.PageNumberPagination',
    'PAGE_SIZE': 12,
    'DEFAULT_SCHEMA_CLASS': 'drf_spectacular.openapi.AutoSchema',
    'DEFAULT_THROTTLE_RATES': {'anon': '120/min', 'auth': '5/min'},
    'EXCEPTION_HANDLER': 'apps.comun.excepciones.manejador',
}

SIMPLE_JWT = {
    'ACCESS_TOKEN_LIFETIME': timedelta(minutes=15),
    'REFRESH_TOKEN_LIFETIME': timedelta(days=1),
    'ROTATE_REFRESH_TOKENS': True,
    'BLACKLIST_AFTER_ROTATION': True,
    'UPDATE_LAST_LOGIN': False,
    'AUTH_HEADER_TYPES': ('Bearer',),
    'USER_ID_FIELD': 'id_usuario',  # llave del usuario único (tabla "usuario")
}

SPECTACULAR_SETTINGS = {
    'TITLE': 'BioTour API',
    'DESCRIPTION': 'API REST de Reservas (viajero y emprendedor) y API de integración del portal.',
    'VERSION': '1.0.0',
    'SERVE_INCLUDE_SCHEMA': False,
}

# Solo si otro sitio web necesita llamar a la API; React se sirve desde el mismo Django y no lo necesita.
CORS_ALLOWED_ORIGINS = [o.strip() for o in env('CORS_ALLOWED_ORIGINS', '').split(',') if o.strip()]

# Cifrado de los datos bancarios del prestador.
FERNET_KEY = env('FERNET_KEY', '')
# Versión vigente de los Términos y Condiciones de Reservas.
TERMINOS_VERSION_VIGENTE = '1.0'
# Contraseña de las cuentas de demostración (comando cargar_datos_demo).
DEMO_PASSWORD = env('DEMO_PASSWORD', '')
# WhatsApp de BioTour para el plan a convenir, formato 569XXXXXXXX (opcional).
BIOTOUR_WHATSAPP = env('BIOTOUR_WHATSAPP', '')

# ---------------------------------------------------------------- Registro de eventos (monitoreo)
LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'formatters': {
        'simple': {'format': '{asctime} [{levelname}] {name}: {message}', 'style': '{'},
    },
    'handlers': {
        'consola': {'class': 'logging.StreamHandler', 'formatter': 'simple'},
        'archivo': {
            'class': 'logging.handlers.RotatingFileHandler',
            'filename': BASE_DIR / 'logs' / 'biotour.log',
            'maxBytes': 2 * 1024 * 1024,
            'backupCount': 3,
            'formatter': 'simple',
            'encoding': 'utf-8',
        },
    },
    'loggers': {
        'django': {'handlers': ['consola', 'archivo'], 'level': 'WARNING'},
        'biotour': {'handlers': ['consola', 'archivo'], 'level': 'INFO'},
    },
}
