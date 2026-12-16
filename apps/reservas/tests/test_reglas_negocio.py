"""Criterio de terminado de la Fase 1: reglas de negocio del modelo de datos."""
from datetime import date, datetime, time, timedelta
from decimal import Decimal

import pytest
from django.db import IntegrityError, transaction
from django.utils import timezone

from apps.calificaciones.services import estado_permanencia, promedio_visible, rango
from apps.catalogo.alta import registrar_emprendimiento
from apps.catalogo.models import Disponibilidad, Modalidad, ServicioAdicional
from apps.reservas.models import Reserva
from apps.reservas.services import calcular_total, porcentaje_devolucion
from apps.usuarios.models import PerfilEmprendedor, Usuario


@pytest.fixture
def emprendedor(db):
    return Usuario.objects.create_user("emp@test.cl", "Clave.Segura123", nombre="Emp",
                                       rol="EMPRENDEDOR")


@pytest.fixture
def camping(emprendedor):
    return registrar_emprendimiento(
        emprendedor=emprendedor, nombre="Camping", descripcion="x", tipo="ALOJAMIENTO",
        categoria="CAMPING", comuna="SANTA_BARBARA", estado="PUBLICADO")


@pytest.fixture
def sitio(camping):
    return Modalidad.objects.create(emprendimiento=camping, nombre="Sitio", precio=12000,
                                    tipo_precio="POR_PERSONA_NOCHE", capacidad_maxima=6)


# --- Totales (7.15 B, CP-10) --------------------------------------------------
def test_cp10_total_con_adicionales(camping, sitio):
    tinaja = ServicioAdicional.objects.create(emprendimiento=camping, nombre="Tinaja",
                                              precio=15000, tipo_cobro="POR_RESERVA")
    desayuno = ServicioAdicional.objects.create(emprendimiento=camping, nombre="Desayuno",
                                                precio=5000, tipo_cobro="POR_PERSONA_NOCHE")
    cot = calcular_total(sitio, date(2027, 1, 10), date(2027, 1, 12), 2,
                         [(tinaja, 1), (desayuno, 1)])
    assert cot.subtotal_modalidad == 48000
    assert cot.total_adicionales == 35000
    assert cot.total_estimado == 83000


def test_experiencia_cuenta_una_noche(emprendedor):
    canopy = registrar_emprendimiento(
        emprendedor=emprendedor, nombre="Canopy", descripcion="x", tipo="EXPERIENCIA",
        categoria="CANOPY", comuna="ANTUCO")
    circuito = Modalidad.objects.create(emprendimiento=canopy, nombre="300 m", precio=18000,
                                        tipo_precio="POR_PERSONA", capacidad_maxima=10)
    equipo = ServicioAdicional.objects.create(emprendimiento=canopy, nombre="GoPro",
                                              precio=8000, tipo_cobro="POR_UNIDAD",
                                              cantidad_maxima=3)
    cot = calcular_total(circuito, date(2027, 1, 10), date(2027, 1, 10), 3, [(equipo, 2)])
    assert cot.noches == 1
    assert cot.total_estimado == 18000 * 3 + 8000 * 2


def test_precio_desde_se_recalcula(camping, sitio):
    Modalidad.objects.create(emprendimiento=camping, nombre="Barato", precio=9000,
                             tipo_precio="POR_PERSONA_NOCHE", capacidad_maxima=2)
    camping.refresh_from_db()
    assert camping.precio_desde == 9000


# --- Disponibilidad (7.8, RNF-04) ---------------------------------------------
def test_unique_modalidad_fecha(sitio):
    Disponibilidad.objects.create(modalidad=sitio, fecha=date(2027, 2, 1), estado="BLOQUEADA")
    with pytest.raises(IntegrityError), transaction.atomic():
        Disponibilidad.objects.create(modalidad=sitio, fecha=date(2027, 2, 1),
                                      estado="BLOQUEADA")


# --- Devolución (7.15 G, CP-24 y CP-25) ---------------------------------------
def _inicio(dias=0, horas=0):
    ahora = timezone.make_aware(datetime(2027, 3, 1, 12, 0))
    return ahora, ahora + timedelta(days=dias, hours=horas)


@pytest.mark.parametrize("politica,dias,horas,esperado", [
    ("MODERADA", 3, 0, 50), ("MODERADA", 6, 0, 100), ("MODERADA", 0, 10, 0),
    ("ESTRICTA", 10, 0, 50), ("ESTRICTA", 14, 0, 100), ("ESTRICTA", 6, 23, 0),
    ("FLEXIBLE", 1, 0, 100), ("FLEXIBLE", 0, 23, 0),
])
def test_cp24_porcentaje_devolucion(politica, dias, horas, esperado):
    ahora, inicio = _inicio(dias, horas)
    assert porcentaje_devolucion(politica, inicio, ahora) == esperado


def test_cp25_reserva_conserva_politica_copiada(camping, sitio):
    viajero = Usuario.objects.create_user("v@test.cl", "Clave.Segura123", nombre="V")
    camping.politica_cancelacion = "FLEXIBLE"
    camping.save()
    reserva = Reserva.objects.create(
        viajero=viajero, modalidad=sitio, fecha_inicio=date(2027, 1, 1),
        fecha_fin=date(2027, 1, 2), cantidad_personas=1, precio_unitario=12000,
        tipo_precio="POR_PERSONA_NOCHE", politica_cancelacion=camping.politica_cancelacion,
        hora_inicio_servicio=time(15), subtotal_modalidad=12000, total_estimado=12000,
        estado="ACEPTADA")
    camping.politica_cancelacion = "ESTRICTA"
    camping.save()
    reserva.refresh_from_db()
    assert reserva.politica_cancelacion == "FLEXIBLE"
    assert reserva.codigo.startswith("BT-")


# --- Calificaciones (7.15 J y K, CP-30, CP-31, CP-32) --------------------------
def test_cp30_redondeo_y_rango_vs_permanencia():
    assert promedio_visible(4.45) == Decimal("4.5")
    assert rango(4.45) == "Excelente"
    assert estado_permanencia(4.45, 10) == "ACTIVO"
    assert promedio_visible(2.96) == Decimal("3.0")
    assert rango(2.96) == "Bueno"
    assert estado_permanencia(2.96, 5) == "SUSPENDIDO"


def test_cp31_sin_evaluaciones():
    assert rango(None) == "Nuevo en BioTour"
    assert estado_permanencia(None, 0) == "NUEVO"


def test_cp32_menos_de_cinco_no_suspende():
    assert estado_permanencia(2.5, 4) == "EN_OBSERVACION"
    assert estado_permanencia(4.6, 5) == "ACTIVO_DESTACADO"


# --- Cifrado (12.4) ----------------------------------------------------------
def test_datos_bancarios_cifrados(emprendedor):
    from django.db import connection

    perfil = PerfilEmprendedor.objects.create(
        usuario=emprendedor, razon_social="X", telefono_contacto="1", correo_contacto="a@b.cl",
        numero_cuenta="98765432")
    with connection.cursor() as c:
        c.execute("SELECT numero_cuenta FROM perfil_emprendedor WHERE id=%s", [perfil.id])
        guardado = c.fetchone()[0]
    assert guardado != "98765432"
    assert PerfilEmprendedor.objects.get(pk=perfil.pk).numero_cuenta == "98765432"
