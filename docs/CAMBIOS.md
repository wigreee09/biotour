# Qué cambió al unir los proyectos

- **A** = Portal Público y Gestión · **B** = Reservas · **C** = prototipo del docente.
- 296 archivos de A y B quedaron idénticos. Se modificaron 46 de A y 61 de B, y se agregaron los que se indican abajo.
- Ninguna prueba de A fue modificada.

## 1. Puntos de encuentro

| Tema | Archivos | Qué hace |
|---|---|---|
| Un proyecto | `config/settings.py`, `config/urls.py`, `config/settings_pruebas.py`, `pytest.ini`, `conftest.py`, `requirements.txt`, `.env.example`, `README.md` | Une las aplicaciones en Django 5.2. La API de B queda en `/api/reservas/v1/` |
| Un usuario | `apps/cuentas/models.py`, migración `cuentas/0002` | Usuario de A más los campos de B. `apps/usuarios` conserva solo el perfil del emprendedor |
| Un emprendimiento | `apps/emprendimientos/models.py`, migración `0003`, `apps/catalogo/models.py`, `apps/catalogo/alta.py` | Emprendimiento de A más la ficha de reserva de B. Modalidades, adicionales y reservas cuelgan de él |
| Un plan y una suscripción | `apps/afiliacion/models.py`, `apps/membresias/models.py` | Tablas de A más beneficios y renovación de B. `apps/suscripciones` desaparece |
| Comunas | `apps/catalogos`, migraciones `0003` y `0004` | Se agregan código y las comunas de B. Las nuevas parten inactivas, para no cambiar los formularios de A |
| Un inicio de sesión | `apps/usuarios/views.py`, `urls.py` y `authentication.py`; en React `AuthContext.jsx`, `Login.jsx`, `authService.js`, `api.js` | Puente `auth/desde-sesion/`. Cerrar sesión en un lado cierra el otro |
| React en `/app/` | `apps/comun/react.py`, `frontend/vite.config.js`, `main.jsx`, `router.jsx`, `utils/rutas.js`, `frontend/dist` | Django entrega React compilado |
| Un menú | `templates/base.html`, `Header.jsx` | El mismo menú en ambos lados, según el rol |
| Botón "Reservar" | `apps/emprendimientos/ficha.py`, `ficha.html`, `FichaEmprendimiento.jsx` | Cada modalidad de la ficha pública abre su reserva |
| Reseñas | `apps/calificaciones/services.py` y `models.py`, `apps/calidad/resenas.py` | La evaluación del viajero llega a "Reseñas por revisar" y la calificación se calcula una sola vez |
| Cambios propuestos | `apps/panel/cambios.py`, `views_cambios.py`, `cambios.html` | B dejaba estas solicitudes esperando a un panel que no existía. BioTour las resuelve sin ver datos bancarios |
| Aprobar una afiliación | `apps/panel/servicios.py` | Al aprobar, crea también el perfil que necesita el Espacio Emprendedor |
| Diseño | `static/css/variables.css`, `biotour.css`, `static/vendor/bootstrap`, `static/fonts`, estilos de 7 plantillas | Guía de estilo de B en las pantallas de A |
| Datos | `cargar_datos_demo`, `biotour_unificado.sql` | Demostración única: 6 emprendimientos, reservas, reseñas, membresías, visitas y una postulación |

## 2. Cambios mínimos en A

| Archivo | Qué y por qué |
|---|---|
| Migraciones `0001` y `0002` | `CheckConstraint(check=…)` pasa a `condition=…`, que exige Django 5.2 |
| `apps/api/vista.py`, `apps/api/views.py`, `apps/calidad/api.py` | La API `/api/v1/` fija su propia autenticación, para responder igual que antes junto a la API de B |
| `apps/calidad` | El comentario admite 2.000 caracteres, el largo que permitía B |
| `apps/afiliacion/forms.py`, `apps/contenido/forms.py` | Muestran solo comunas activas |
| `apps/membresias/views.py` | Un pago simulado ya no se puede aprobar si la pasarela real está activa |
| `config/settings.py` | Una variable vacía usa su valor por defecto. Con `DJANGO_DEBUG=0` se exige una clave secreta propia |
| Plantillas | Calificación con un decimal y colores de la nueva paleta |
| `locale/` | Seis textos nuevos del menú en inglés y portugués |

## 3. Cambios mínimos en B

| Archivo | Qué y por qué |
|---|---|
| Serializadores, filtros, vistas y migraciones | Leen los campos del emprendimiento, plan y usuario únicos. Las respuestas a React mantienen su forma |
| `apps/*/admin.py` | Se retiran del Django Admin reservas, evaluaciones y perfiles bancarios: la administración no debe verlos |
| `MiPlan.jsx` | Botón "Pagar mi plan". El texto decía que se pagaba por transferencia con 5 días de gracia; ahora describe el pago en línea |
| `Header.jsx` | "Gestionar reservas" pasa a "Mis reservas" y se agrega "Explorar", como pide el menú |
| `frontend/package.json` | Sin el comando `dev`: React se usa siempre desde Django |
| Pruebas | Nuevo prefijo de la API, creación de emprendimientos y planes con las tablas únicas, conteo de la demostración (3 a 6) y textos del menú. No se quitó ninguna |

No se incluyeron los archivos de Docker, `gunicorn` ni `django-environ` de B, que ya no se usan. `pymongo` tampoco aparece: B ya no utilizaba MongoDB.

## 4. Fase 2: Mercado Pago de prueba (desde C)

| Archivo | Origen en C |
|---|---|
| `apps/membresias/mp.py` | `portal/mp.py` |
| `apps/membresias/ordenes.py` | `portal/services.py` y `views.py` (crear, reutilizar y conciliar órdenes) |
| `OrdenPago` y `PagoMembresia.referencia` / `en_revision` | `Orden` y `Cuota` |
| `templates/membresias/pago_mp.html`, `static/js/pago-mp.js` | `checkout.html`, `payment-watch.js` |
| `conciliar_pagos` | Comando del mismo nombre |
| `docs/BioTour_Matriz_Campos.csv` | Matriz completa: 223 campos |

No se incorporó de C: cobro proporcional al subir de plan, avisos de vencimiento, BioTour Emprende, pago de reservas con tarjeta ni comprobantes. El motivo está en la matriz, campo por campo.
