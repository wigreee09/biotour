"""Propuestas de cambio que BioTour aprueba (sección 8.1, decisión D-01).

BioTour las revisa en su panel (/panel/cambios/, apps.panel.cambios), que aplica los cambios aprobados.
"""
import uuid

from django.core.files.storage import default_storage
from PIL import Image, UnidentifiedImageError

from apps.comun.actividad import registrar
from apps.comun.cifrado import cifrar
from apps.comun.notificaciones import notificar

from .models import SolicitudCambio

T = SolicitudCambio.Tipo
CAMPOS_INFO = {"nombre", "descripcion", "categoria", "comuna", "sector", "direccion_exacta",
               "latitud", "longitud", "indicaciones_acceso", "accesible",
               "accesibilidad_detalle", "actividades"}
CAMPOS_BANCO = {"banco", "tipo_cuenta", "numero_cuenta", "titular", "rut_titular"}
FORMATOS = {"JPEG": ".jpg", "PNG": ".png", "WEBP": ".webp"}
MAX_BYTES = 5 * 1024 * 1024


class ErrorCambio(Exception):
    def __init__(self, errores):
        super().__init__(str(errores))
        self.errores = errores


def _datos_actuales(emp, campos):
    actuales = {}
    for c in campos:
        if c == "actividades":
            actuales[c] = list(emp.actividades.values_list("id", flat=True))
        elif c == "comuna":
            actuales[c] = emp.comuna.codigo
        else:
            valor = getattr(emp, "subtipo" if c == "categoria" else c)
            actuales[c] = str(valor) if valor is not None and not isinstance(
                valor, (bool, int, str)) else valor
    return actuales


def crear(usuario, emp, tipo, datos_nuevos, datos_actuales=None, comentario="",
          modalidad_id=None, unica=False):
    """Crea la propuesta y avisa a BioTour. `unica`: reemplaza la pendiente del mismo tipo."""
    if unica:
        SolicitudCambio.objects.filter(emprendedor=usuario, tipo=tipo,
                                       estado=SolicitudCambio.Estado.PENDIENTE,
                                       emprendimiento=emp).delete()
    s = SolicitudCambio.objects.create(
        emprendedor=usuario, emprendimiento=emp, modalidad_id=modalidad_id, tipo=tipo,
        datos_actuales=datos_actuales, datos_nuevos=datos_nuevos,
        comentario_emprendedor=(comentario or "").strip()[:1000])
    registrar(usuario, f"cambio.propuesto.{tipo.lower()}", "solicitud_cambio", s.id)
    origen = emp.nombre if emp else usuario.nombre
    notificar("cambio_propuesto", "Nueva propuesta de cambio",
              f"{origen} propone: {s.get_tipo_display().lower()}.", destinatario_rol="ADMIN",
              enlace="/panel/cambios/", datos={"solicitud_id": s.id})
    return s


def proponer(usuario, emp, tipo, datos_nuevos, comentario=""):
    tipo = (tipo or "").upper()
    if tipo == T.INFORMACION_PUBLICA:
        permitidos = CAMPOS_INFO
    elif tipo == T.DATOS_BANCARIOS:
        permitidos = CAMPOS_BANCO
    else:
        raise ErrorCambio({"tipo": ["Tipo de cambio no válido."]})
    datos = {k: v for k, v in (datos_nuevos or {}).items() if k in permitidos}
    if not datos:
        raise ErrorCambio({"datos_nuevos": ["No hay cambios que proponer."]})
    if tipo == T.DATOS_BANCARIOS:
        actuales = None  # nunca se copian datos bancarios en claro
        datos = {k: cifrar(str(v)) for k, v in datos.items()}
    else:
        actuales = _datos_actuales(emp, datos.keys())
    return crear(usuario, emp, tipo, datos, actuales, comentario, unica=True).id


def proponer_foto(usuario, emp, archivo, texto_alternativo, modalidad_id=None):
    if archivo is None:
        raise ErrorCambio({"imagen": ["Adjunta una imagen."]})
    if archivo.size > MAX_BYTES:
        raise ErrorCambio({"imagen": ["La imagen supera los 5 MB."]})
    try:
        img = Image.open(archivo)
        img.verify()  # comprueba el tipo REAL del archivo (CP-13)
        formato = img.format
    except (UnidentifiedImageError, OSError):
        raise ErrorCambio({"imagen": ["El archivo no es una imagen válida."]})
    if formato not in FORMATOS:
        raise ErrorCambio({"imagen": ["Formato permitido: JPG, PNG o WebP."]})
    if modalidad_id and not emp.modalidades.filter(pk=modalidad_id).exists():
        raise ErrorCambio({"modalidad_id": ["La modalidad no pertenece a tu emprendimiento."]})
    archivo.seek(0)
    relativa = default_storage.save(f"pendientes/{uuid.uuid4().hex}{FORMATOS[formato]}", archivo)
    return crear(usuario, emp, T.FOTOGRAFIA,
                 {"archivo": relativa, "texto_alternativo": texto_alternativo or emp.nombre},
                 modalidad_id=int(modalidad_id) if modalidad_id else None).id


def proponer_eliminar_foto(usuario, emp, foto_id):
    if not emp.medios.filter(pk=foto_id, tipo="FOTO").exists():
        raise ErrorCambio({"foto_id": ["La foto no pertenece a tu emprendimiento."]})
    return crear(usuario, emp, T.ELIMINAR_FOTOGRAFIA, {"foto_id": foto_id},
                 {"foto_id": foto_id}).id


def listar(usuario):
    resultado = []
    for s in SolicitudCambio.objects.filter(emprendedor=usuario)[:100]:
        nuevos = s.datos_nuevos or {}
        if s.tipo == T.DATOS_BANCARIOS:
            nuevos = {k: "••••" for k in nuevos}  # nunca se devuelven al navegador
        resultado.append({
            "id": s.id, "emprendimiento_id": s.emprendimiento_id, "tipo": s.tipo,
            "tipo_texto": s.get_tipo_display(), "estado": s.estado,
            "estado_texto": s.get_estado_display(), "datos_nuevos": nuevos,
            "datos_actuales": s.datos_actuales, "comentario_admin": s.comentario_admin,
            "creado_en": s.creado_en, "revisado_en": s.revisado_en,
        })
    return resultado


def pendientes(usuario):
    return SolicitudCambio.objects.filter(emprendedor=usuario,
                                          estado=SolicitudCambio.Estado.PENDIENTE).count()
