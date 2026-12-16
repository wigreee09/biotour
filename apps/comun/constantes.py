"""Listas controladas compartidas por todas las apps (sección 7.16)."""
from django.db import models


class Comuna(models.TextChoices):
    # Provincia de Concepción
    CONCEPCION = "CONCEPCION", "Concepción"
    CORONEL = "CORONEL", "Coronel"
    CHIGUAYANTE = "CHIGUAYANTE", "Chiguayante"
    FLORIDA = "FLORIDA", "Florida"
    HUALPEN = "HUALPEN", "Hualpén"
    HUALQUI = "HUALQUI", "Hualqui"
    LOTA = "LOTA", "Lota"
    PENCO = "PENCO", "Penco"
    SAN_PEDRO_DE_LA_PAZ = "SAN_PEDRO_DE_LA_PAZ", "San Pedro de la Paz"
    SANTA_JUANA = "SANTA_JUANA", "Santa Juana"
    TALCAHUANO = "TALCAHUANO", "Talcahuano"
    TOME = "TOME", "Tomé"
    # Provincia de Arauco
    ARAUCO = "ARAUCO", "Arauco"
    CANETE = "CANETE", "Cañete"
    CONTULMO = "CONTULMO", "Contulmo"
    CURANILAHUE = "CURANILAHUE", "Curanilahue"
    LEBU = "LEBU", "Lebu"
    LOS_ALAMOS = "LOS_ALAMOS", "Los Álamos"
    TIRUA = "TIRUA", "Tirúa"
    # Provincia de Biobío
    ALTO_BIOBIO = "ALTO_BIOBIO", "Alto Biobío"
    ANTUCO = "ANTUCO", "Antuco"
    CABRERO = "CABRERO", "Cabrero"
    LAJA = "LAJA", "Laja"
    LOS_ANGELES = "LOS_ANGELES", "Los Ángeles"
    MULCHEN = "MULCHEN", "Mulchén"
    NACIMIENTO = "NACIMIENTO", "Nacimiento"
    NEGRETE = "NEGRETE", "Negrete"
    QUILACO = "QUILACO", "Quilaco"
    QUILLECO = "QUILLECO", "Quilleco"
    SAN_ROSENDO = "SAN_ROSENDO", "San Rosendo"
    SANTA_BARBARA = "SANTA_BARBARA", "Santa Bárbara"
    TUCAPEL = "TUCAPEL", "Tucapel"
    YUMBEL = "YUMBEL", "Yumbel"


class PoliticaCancelacion(models.TextChoices):
    FLEXIBLE = "FLEXIBLE", "Flexible"
    MODERADA = "MODERADA", "Moderada"
    ESTRICTA = "ESTRICTA", "Estricta"
