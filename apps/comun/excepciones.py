"""Formato único de errores de la API (sección 9): {"error": "...", "detalle": {...}}."""
from rest_framework.views import exception_handler

MENSAJES = {
    400: "Revisa los datos ingresados.",
    401: "Debes iniciar sesión.",
    403: "No tienes permiso para realizar esta acción.",
    404: "No encontrado.",
    405: "Método no permitido.",
    409: "La acción no se puede realizar en el estado actual.",
    429: "Demasiados intentos. Espera un momento e intenta de nuevo.",
}


class Conflicto(Exception):
    """Lanzar desde servicios/vistas para responder 409."""

    def __init__(self, mensaje):
        super().__init__(mensaje)
        self.mensaje = mensaje


def manejador(exc, context):
    from rest_framework.response import Response

    if isinstance(exc, Conflicto):
        return Response({"error": exc.mensaje, "detalle": {}}, status=409)
    respuesta = exception_handler(exc, context)
    if respuesta is None:
        return None
    datos = respuesta.data
    if isinstance(datos, dict) and "error" in datos:
        return respuesta
    if isinstance(datos, dict) and set(datos) <= {"detail", "code", "messages"}:
        mensaje = (MENSAJES[404] if respuesta.status_code == 404
                   else str(datos.get("detail", MENSAJES.get(respuesta.status_code, "Error."))))
        detalle = {}
    else:
        if isinstance(datos, list):
            datos = {"non_field_errors": datos}
        detalle = datos
        generales = datos.get("non_field_errors") if isinstance(datos, dict) else None
        mensaje = str(generales[0]) if generales else MENSAJES.get(respuesta.status_code,
                                                                   "Error.")
    respuesta.data = {"error": mensaje, "detalle": detalle}
    return respuesta
