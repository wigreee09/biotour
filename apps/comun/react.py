"""Entrega la aplicación React de Reservas (viajero y Espacio Emprendedor) en /app/.

React ya viene compilado en frontend/dist; sus archivos se sirven como estáticos en /static/app/.
"""
from django.conf import settings
from django.http import HttpResponse
from django.middleware.csrf import get_token
from django.utils.html import format_html
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_GET


@require_GET
@never_cache
def aplicacion(request, ruta=""):
    indice = settings.REACT_DIST / "index.html"
    if not indice.exists():
        return HttpResponse("Falta compilar React: en la carpeta frontend ejecuta npm install y "
                            "npm run build.", status=503, content_type="text/plain; charset=utf-8")
    # La cookie CSRF no se puede leer desde JavaScript: el token va en la página, como en los formularios.
    meta = format_html('<meta name="csrf-token" content="{}" />', get_token(request))
    html = indice.read_text(encoding="utf-8").replace("</head>", f"{meta}</head>", 1)
    return HttpResponse(html)
