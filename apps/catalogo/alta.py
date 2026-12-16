"""Alta directa de un emprendimiento ya aprobado, para los datos demo y las pruebas.

En el uso normal el emprendimiento nace al aprobar una solicitud (apps.panel.servicios.aprobar_solicitud). Aquí
se crean los mismos registros de una vez: solicitud aprobada, emprendimiento y datos del formal (o del informal, si se
indica whatsapp). Recibe los nombres de campo del módulo de Reservas (categoria="CAMPING", comuna="SANTA_JUANA").
"""
from datetime import timedelta

from django.db import transaction
from django.utils import timezone

from apps.afiliacion.models import Plan, SolicitudAfiliacion
from apps.catalogos.models import Categoria, Comuna, PoliticaCancelacion
from apps.cuentas.validadores import digito_verificador
from apps.emprendimientos.models import (Emprendimiento, EmprendimientoFormal,
                                         EmprendimientoInformal, Subtipo, tipo_servicio)


def rut_de_prueba(numero):
    cuerpo = str(20_000_000 + numero)
    return f"{cuerpo}-{digito_verificador(cuerpo)}"


@transaction.atomic
def registrar_emprendimiento(*, emprendedor, nombre, categoria, comuna, descripcion="",
                             estado="BORRADOR", politica_cancelacion="MODERADA", tipo=None,
                             plan="P1", admin=None, whatsapp=None, **ficha):
    ahora = timezone.now()
    modalidad = "INFORMAL" if whatsapp else "FORMAL"
    comuna = Comuna.objects.get(codigo=comuna)
    general = "Hospedaje" if tipo_servicio(Subtipo(categoria)) == "ALOJAMIENTO" else "Servicios turísticos"
    general = Categoria.objects.get(nombre=general)
    solicitud = SolicitudAfiliacion.objects.create(
        comuna=comuna, categoria=general, plan=Plan.objects.get(codigo=plan), admin_revisor=admin,
        situacion_tributaria="SIN_INICIO" if whatsapp else "CON_INICIO", tipo_persona="NATURAL",
        rut_solicitante=rut_de_prueba(SolicitudAfiliacion.objects.count()),
        nombre_responsable=emprendedor.nombre, nombre_emprendimiento=nombre,
        telefono_privado="+56 9 1234 5678", whatsapp=whatsapp, email_contacto=emprendedor.email,
        direccion_exacta=ficha.get("direccion_exacta") or comuna.nombre,
        descripcion_propuesta=descripcion, acepta_terminos=True, acepta_compromiso_calidad=True,
        estado="APROBADA", modalidad_aprobada=modalidad, fecha_resolucion=ahora)
    emp = Emprendimiento.objects.create(
        solicitud=solicitud, emprendedor=emprendedor, comuna=comuna, categoria=general,
        nombre=nombre, descripcion=descripcion, subtipo=categoria,
        tipo=tipo or tipo_servicio(Subtipo(categoria)), tipo_formalizacion=modalidad, estado=estado,
        fecha_publicacion=ahora if estado == "PUBLICADO" else None, **ficha)
    if whatsapp:
        EmprendimientoInformal.objects.create(
            emprendimiento=emp, whatsapp=whatsapp,
            fecha_limite_formalizacion=timezone.localdate() + timedelta(days=180))
        return emp
    EmprendimientoFormal.objects.create(
        emprendimiento=emp, tipo_persona="NATURAL", rut=solicitud.rut_solicitante,
        inicio_actividades_verificado=True, fecha_verificacion=ahora, admin_verificador=admin,
        politica=PoliticaCancelacion.objects.get(nombre__iexact=politica_cancelacion))
    return emp
