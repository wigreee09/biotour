from django.db import connection
from drf_spectacular.utils import extend_schema
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView


class SaludView(APIView):
    """Comprueba que la API y MySQL responden (útil para el despliegue)."""

    permission_classes = [AllowAny]
    authentication_classes = []

    @extend_schema(summary="Estado de la API y de la base de datos", tags=["salud"])
    def get(self, request):
        try:
            with connection.cursor() as cursor:
                cursor.execute("SELECT VERSION()")
                mysql = {"ok": True, "version": cursor.fetchone()[0]}
        except Exception as exc:  # noqa: BLE001 – se informa cualquier falla de conexión
            mysql = {"ok": False, "error": exc.__class__.__name__}
        return Response({"api": "ok", "mysql": mysql, "ok": mysql["ok"]},
                        status=200 if mysql["ok"] else 503)
