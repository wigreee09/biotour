"""Campana de notificaciones (sección 9.4), para todos los roles."""
from django.db.models import Q
from django.shortcuts import get_object_or_404
from drf_spectacular.utils import extend_schema
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Notificacion


def mis_notificaciones(usuario):
    filtro = Q(destinatario=usuario)
    if usuario.rol == "ADMINISTRADOR":
        filtro |= Q(destinatario_rol="ADMIN")
    return Notificacion.objects.filter(filtro)


@extend_schema(tags=["notificaciones"])
class NotificacionesView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        qs = mis_notificaciones(request.user)
        lista = qs.filter(leida=False) if request.query_params.get("no_leidas") == "1" else qs
        return Response({
            "no_leidas": qs.filter(leida=False).count(),
            "resultados": [{"id": n.id, "tipo": n.tipo, "titulo": n.titulo,
                            "mensaje": n.mensaje, "enlace": n.enlace, "leida": n.leida,
                            "creado_en": n.creado_en} for n in lista[:30]],
        })


@extend_schema(tags=["notificaciones"])
class MarcarLeidaView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, pk):
        n = get_object_or_404(mis_notificaciones(request.user), pk=pk)
        n.leida = True
        n.save(update_fields=["leida"])
        return Response(status=204)


@extend_schema(tags=["notificaciones"])
class MarcarTodasView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        mis_notificaciones(request.user).filter(leida=False).update(leida=True)
        return Response(status=204)
