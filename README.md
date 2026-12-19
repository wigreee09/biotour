# BioTour

Plataforma de turismo rural y de naturaleza de la Región del Biobío. Reúne en **un solo proyecto**, con una base de datos, un usuario y un inicio de sesión:

- **Portal Público y Gestión:** portada, buscador, fichas, afiliación de emprendedores, panel de administración e idiomas (español, inglés y portugués).
- **Reservas:** todo lo del viajero y el Espacio Emprendedor, hecho en React y servido por Django en `/app/`.
- **Pago de planes:** simulado para la demostración, o con Mercado Pago en modo de prueba según la guía del docente.

## Qué hace cada perfil

| Perfil | Qué puede hacer |
|---|---|
| Viajero | Buscar, reservar, ver y cancelar sus reservas, evaluar su experiencia |
| Emprendedor | Responder solicitudes, calendario, modalidades y adicionales, su ficha, evaluaciones, Google Calendar, su plan y sus pagos |
| Administrador BioTour | Solicitudes de afiliación, emprendimientos, membresías e ingresos, reseñas, cambios propuestos, calidad, contenido y estadísticas. **No ve** reservas individuales, comprobantes ni cuentas bancarias |

## Tecnologías

Python 3.13 · Django 5.2 LTS · Django REST Framework y JWT · React 19 (Vite) y Bootstrap 5 · MariaDB 10.11 · Backblaze B2 (compatible con S3) · Waitress y WhiteNoise.

## Instalación en Windows, paso a paso

### 1. Programas

1. **Python 3.13**: <https://www.python.org/downloads/> (marcar "Add python.exe to PATH").
2. **MariaDB 10.11**: <https://mariadb.org/download/> (elegir la versión 10.11, paquete MSI).
3. **XAMPP**, solo para usar phpMyAdmin: <https://www.apachefriends.org/es/>.
4. **Node 22**, solo si se va a modificar React: <https://nodejs.org/>.

> Django 5.2 **no funciona** con la MariaDB 10.4 que trae XAMPP. Por eso se instala MariaDB 10.11 aparte, en otro puerto, sin tocar XAMPP.

### 2. MariaDB 10.11 en el puerto 3307

En el instalador:

1. Definir una contraseña para `root` y anotarla.
2. Marcar **"Use UTF8 as default server's character set"**.
3. Dejar **"Install as service"** y, en **TCP port**, escribir `3307`.

Si el puerto 3307 ya está ocupado, usar otro (por ejemplo `3308`) y poner ese mismo número en `DB_PORT` y en phpMyAdmin. Para saber qué puerto quedó, abrir `C:\Program Files\MariaDB 10.11\data\my.ini` y buscar `port=`.

### 3. phpMyAdmin

Abrir `C:\xampp\phpMyAdmin\config.inc.php` y agregar al final, antes de `?>` si existe:

```php
$i++;
$cfg['Servers'][$i]['verbose'] = 'MariaDB 10.11 (BioTour)';
$cfg['Servers'][$i]['host'] = '127.0.0.1';
$cfg['Servers'][$i]['port'] = '3307';
$cfg['Servers'][$i]['auth_type'] = 'cookie';
$cfg['Servers'][$i]['AllowNoPassword'] = false;
```

En el panel de XAMPP iniciar **Apache** (no hace falta MySQL), entrar a <http://localhost/phpmyadmin>, elegir el servidor **MariaDB 10.11 (BioTour)** e ingresar con `root` y su contraseña.

### 4. Crear la base

En phpMyAdmin, pestaña **Bases de datos**: nombre `biotour`, cotejamiento `utf8mb4_unicode_ci`, **Crear**.

### 5. Instalar el proyecto

Abrir una terminal en esta carpeta (la que contiene `manage.py`):

```powershell
py -3.13 -m venv venv
.\venv\Scripts\python.exe -m pip install -r requirements.txt
copy .env.example .env
```

### 6. Completar el archivo `.env`

Generar las dos claves:

```powershell
.\venv\Scripts\python.exe -c "import secrets; print(secrets.token_urlsafe(50))"
.\venv\Scripts\python.exe -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"
```

Abrir `.env` y completar como mínimo:

| Variable | Qué poner |
|---|---|
| `DJANGO_SECRET_KEY` | El primer resultado |
| `FERNET_KEY` | El segundo resultado |
| `DB_PASSWORD` | La contraseña de `root` de MariaDB 10.11 |
| `DB_PORT` | El puerto de MariaDB 10.11 (vacío = 3307) |
| `DEMO_PASSWORD` | La contraseña que tendrán todas las cuentas demo |

Lo demás puede quedar vacío. El `.env` **nunca** se sube a GitHub ni se comparte.

### 7. Crear las tablas, cargar la demostración e iniciar

```powershell
.\venv\Scripts\python.exe manage.py migrate
.\venv\Scripts\python.exe manage.py cargar_datos_demo
.\venv\Scripts\python.exe manage.py runserver
```

Abrir <http://127.0.0.1:8000>. Para detener el servidor: `Ctrl + C`.

`cargar_datos_demo --borrar` vuelve a dejar los datos demo como al principio; las fechas se calculan desde el día en que se ejecuta.

**Otra forma, con phpMyAdmin:** en vez de `migrate` y `cargar_datos_demo`, importar `biotour_unificado.sql` dentro de la base `biotour` y asignar la contraseña a las cuentas, que vienen sin ella:

```powershell
.\venv\Scripts\python.exe manage.py cargar_datos_demo --solo-claves
```

Las fotos de ese archivo están en la carpeta `media/`. Si no la tienes (por ejemplo, al clonar desde Git), usa `migrate` y `cargar_datos_demo`.

## Cuentas de demostración

La contraseña de todas es el valor de `DEMO_PASSWORD`.

| Rol | Correo |
|---|---|
| Administrador | `admin@demo.biotour.cl` |
| Viajero | `camila@demo.biotour.cl`, `alex@demo.biotour.cl` |
| Emprendedor | `cabanas@demo.biotour.cl` (Plan 2), `canopy@…`, `camping@…`, `refugio@…` (calificación baja), `hostal@…` (en prueba gratis), `cabalgatas@…` (informal, solo WhatsApp) |

Para crear un administrador propio: `.\venv\Scripts\python.exe manage.py createsuperuser`.

## Correos

Sin configurar nada, BioTour funciona en **modo de prueba**: los correos no salen a internet, quedan escritos en la terminal del servidor. Para poder probar igual:

- El viajero que crea su cuenta ve el botón **Confirmar mi correo ahora**.
- Al aprobar u observar una solicitud, el panel muestra el enlace que recibiría el emprendedor.
- El enlace de "Olvidé mi contraseña" solo aparece en la terminal, para que nadie pueda cambiar la clave de otro.

Para enviar correos reales, completar en `.env` (ejemplo con Gmail) y reiniciar el servidor:

```
EMAIL_BACKEND=django.core.mail.backends.smtp.EmailBackend
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_HOST_USER=tu-cuenta@gmail.com
EMAIL_HOST_PASSWORD=contraseña de aplicación
DEFAULT_FROM_EMAIL=BioTour <tu-cuenta@gmail.com>
```

`EMAIL_HOST_PASSWORD` no es la clave normal de Gmail: es una **contraseña de aplicación** (cuenta de Google, Seguridad, con la verificación en dos pasos activada). Si un correo falla, la operación se guarda igual, el error queda en `logs/biotour.log` y se puede enviar de nuevo desde `/cuenta/reenviar/` o desde el detalle de la solicitud en el panel.

## Direcciones principales

| Dirección | Contenido |
|---|---|
| `/` · `/emprendimientos/` | Portada y buscador |
| `/cuenta/ingresar/` | Único inicio de sesión |
| `/cuenta/olvide-clave/` · `/cuenta/reenviar/` | Contraseña olvidada y reenvío de correos |
| `/app/` | React: viajero y Espacio Emprendedor |
| `/panel/` | Panel BioTour |
| `/membresias/mi-membresia/` | Pago del plan |
| `/api/reservas/v1/` · `/api/docs/` | API de Reservas y su documentación |
| `/api/v1/` | API de integración del Portal (token `RESERVAS_API_TOKEN`) |

**Cómo funciona el inicio de sesión único:** la persona ingresa en el Portal. Al abrir `/app/`, React pide sus tokens a `POST /api/reservas/v1/auth/desde-sesion/`, que exige la sesión y el token CSRF. Salir en cualquiera de los dos lados cierra ambos.

## Pago de planes

`PASARELA_PAGO` en el `.env`:

- **`SIMULADA`** (por defecto): una pantalla permite aprobar o rechazar el pago. Recomendada para presentar sin depender de internet.
- **`MERCADO_PAGO_TEST`**: Mercado Pago de prueba. Completar `MP_ACCESS_TOKEN` y `MP_TEST_USER_ID` con las credenciales de **prueba** del vendedor chileno, y pagar con otra cuenta de prueba. Se abre en otra ventana y el sistema consulta el resultado solo. No necesita una dirección pública.
- **`MERCADO_PAGO`**: pasarela original del Portal (`MERCADOPAGO_ACCESS_TOKEN`).

Reglas del modo de prueba: cada pago tiene una referencia UUID que no cambia; los reintentos no duplican la orden; y la membresía se activa solo cuando el servidor confirma con Mercado Pago la orden, el monto, la moneda y el estado. Si alguien cerró la página antes de tiempo:

```powershell
.\venv\Scripts\python.exe manage.py conciliar_pagos
```

Las equivalencias con el prototipo del docente están en `docs/BioTour_Matriz_Campos.csv`.

## Archivos en la nube

Todas las fotos y documentos pasan por el mismo almacenamiento:

- `USE_OBJECT_STORAGE=0`: carpeta `media/` del PC.
- `USE_OBJECT_STORAGE=1`: bucket privado de Backblaze B2, con las variables `OBJECT_STORAGE_…`. Cada archivo se muestra con un enlace firmado que vence en 1 hora.

Cambiar de un modo a otro no copia los archivos que ya existían. Para la demostración basta con volver a ejecutar `cargar_datos_demo --borrar`.

## Modificar React

El proyecto ya trae React compilado en `frontend/dist`; Node solo se necesita para cambiarlo:

```powershell
cd frontend
npm ci
npm test
npm run build
```

Después, recargar la página con `Ctrl + F5`. `npm run watch` recompila con cada cambio. El menú está en dos archivos que deben mantenerse iguales: `templates/base.html` y `frontend/src/components/comunes/Header.jsx`.

## Modo producción

1. En el `.env`: `DJANGO_DEBUG=0`, `DJANGO_SECRET_KEY` propia y `DJANGO_ALLOWED_HOSTS` con el dominio. Para probar en el propio PC, además `DJANGO_SSL_REDIRECT=0`.
2. Ejecutar:

   ```powershell
   .\venv\Scripts\python.exe manage.py collectstatic --noinput
   .\venv\Scripts\waitress-serve.exe --listen=127.0.0.1:8000 config.wsgi:application
   ```

En este modo las fotos **necesitan la nube** (`USE_OBJECT_STORAGE=1`): Django no entrega la carpeta `media/`, porque ahí también hay documentos privados. Para presentar en el propio PC, usar `runserver` con `DJANGO_DEBUG=1`.

## Pruebas

```powershell
.\venv\Scripts\python.exe -m pytest
```

Resultado esperado: **327 passed** (212 del Portal, 76 de Reservas y 39 de la unión, Mercado Pago y presupuesto). `manage.py test` ejecuta solo las 212 del Portal. Las 26 de React se ejecutan con `npm test` dentro de `frontend`. Prueba de carga: `k6 run pruebas_carga/carga_portal.js`, con el servidor encendido.

## Problemas frecuentes

| Mensaje o síntoma | Solución |
|---|---|
| `MariaDB 10.5 or later is required` | `DB_PORT` apunta a la MariaDB de XAMPP. Usar el puerto de MariaDB 10.11 |
| `Can't connect to MySQL server` | El servicio MariaDB está detenido (buscar "Servicios" en Windows) o `DB_PORT` no corresponde |
| `Access denied for user 'root'` | Revisar `DB_PASSWORD` |
| `Unknown database 'biotour'` | Falta crear la base (paso 4) |
| `Define DEMO_PASSWORD en el .env` | Completar esa variable y repetir el comando |
| `Falta FERNET_KEY en el .env` | Generarla (paso 6) |
| `Ya hay datos demo` | Usar `cargar_datos_demo --borrar` |
| No llega el correo para confirmar la cuenta | Sin correo configurado es normal: ver "Correos" |
| Las cuentas demo no entran después de importar el `.sql` | Ejecutar `cargar_datos_demo --solo-claves` |
| `/app/` avisa que falta compilar React | Falta `frontend/dist`: ver "Modificar React" |
| La página se ve sin estilos en producción | Falta `collectstatic` |
| Las fotos no aparecen en producción | Activar la nube o volver a `DJANGO_DEBUG=1` |
| `That port is already in use` | `manage.py runserver 8001` |

## Estructura

```
config/             Configuración, rutas y servidor
apps/
  cuentas           Usuario único, roles, ingreso y registro
  catalogos         Comunas, categorías, intereses y políticas de cancelación
  afiliacion        Planes y postulaciones de emprendedores
  emprendimientos   Emprendimiento único (formal o informal), fotos y documentos
  membresias        Suscripciones, pagos y Mercado Pago
  contenido · calidad · estadisticas · portal · panel · avisos · api     Portal y gestión
  usuarios          Perfil del emprendedor y puente de sesión para React
  catalogo          Modalidades, adicionales y disponibilidad
  reservas          Solicitudes, cancelaciones y reglas de reserva
  emprendedor       API del Espacio Emprendedor
  calificaciones    Evaluaciones del viajero (se moderan en el panel)
  integraciones     Calendario .ics para Google Calendar
  comun             Cifrado, notificaciones, bitácora y página de React
frontend/           React de Reservas (src) y su versión compilada (dist)
templates/ static/ locale/   Plantillas, estilos y traducciones del Portal
docs/               Matriz de campos del docente
biotour_unificado.sql        Base con datos demo, para phpMyAdmin
```

## Seguridad

- Contraseñas con Argon2; datos bancarios cifrados con `FERNET_KEY`.
- CSRF en todos los formularios y permisos por rol verificados en el servidor.
- Dos disparadores en la base impiden que un emprendimiento sea formal e informal a la vez; solo los formales reciben reservas (Ley 21.713).
- No subir a GitHub: `.env`, `media/`, `venv/`, `staticfiles/` ni `node_modules/` (ya están en `.gitignore`).

## Equipo del Portal

Joaquín Erices Godoy · Claudio Iturra Corvalán · Jonathan Pérez Romero · Cenel Alcide.

# Equipo Paneles Viajeros y Emprendedores

Francisco Grandon - Joaquin Villagrán - Juan Carlos Morales - Paulina Campos.

Docente: Jonathan Edward Garrido Rebolledo.
