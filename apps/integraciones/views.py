from django.http import Http404, HttpResponse

from .ics import generar
from .models import CalendarioIcs


def calendario_ics(request, token):
    """Público con token secreto: regenerarlo invalida el enlace anterior (CP-26)."""
    try:
        cal = CalendarioIcs.objects.select_related("emprendimiento").get(token=token)
    except CalendarioIcs.DoesNotExist:
        raise Http404
    respuesta = HttpResponse(generar(cal.emprendimiento),
                             content_type="text/calendar; charset=utf-8")
    respuesta["Content-Disposition"] = 'inline; filename="biotour.ics"'
    respuesta["Cache-Control"] = "no-store"
    return respuesta
