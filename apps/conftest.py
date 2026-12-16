"""Datos base compartidos por las pruebas de API (viajero y emprendedor)."""
from datetime import timedelta

import pytest
from django.utils import timezone
from rest_framework.test import APIClient

from apps.catalogo.alta import registrar_emprendimiento
from apps.catalogo.models import Modalidad, ServicioAdicional
from apps.usuarios.models import PerfilEmprendedor, Usuario

CLAVE = "Clave.Segura.2026"


@pytest.fixture
def hoy():
    return timezone.localdate()


@pytest.fixture
def emprendedor(db):
    u = Usuario.objects.create_user("emp@test.cl", CLAVE, nombre="Rosa Emp", rol="EMPRENDEDOR")
    PerfilEmprendedor.objects.create(usuario=u, razon_social="Rosa", telefono_contacto="+569",
                                     correo_contacto="contacto@emp.cl", numero_cuenta="555")
    return u


@pytest.fixture
def viajero(db):
    return Usuario.objects.create_user("v@test.cl", CLAVE, nombre="Alex Valdés", rol="VIAJERO",
                                       terminos_version="1.0", declara_mayor_edad=True)


@pytest.fixture
def otro_viajero(db):
    return Usuario.objects.create_user("v2@test.cl", CLAVE, nombre="Camila", rol="VIAJERO",
                                       terminos_version="1.0")


@pytest.fixture
def camping(emprendedor):
    return registrar_emprendimiento(
        emprendedor=emprendedor, nombre="Camping Ribera", descripcion="Río", tipo="ALOJAMIENTO",
        categoria="CAMPING", comuna="SANTA_BARBARA", estado="PUBLICADO",
        direccion_exacta="Camino secreto km 3", politica_cancelacion="MODERADA")


@pytest.fixture
def sitio(camping):
    return Modalidad.objects.create(emprendimiento=camping, nombre="Sitio", precio=12000,
                                    tipo_precio="POR_PERSONA_NOCHE", capacidad_maxima=6)


@pytest.fixture
def adicionales(camping, sitio):
    tinaja = ServicioAdicional.objects.create(emprendimiento=camping, nombre="Tinaja",
                                              precio=15000, tipo_cobro="POR_RESERVA")
    desayuno = ServicioAdicional.objects.create(emprendimiento=camping, nombre="Desayuno",
                                                precio=5000, tipo_cobro="POR_PERSONA_NOCHE")
    tinaja.modalidades.add(sitio)
    desayuno.modalidades.add(sitio)
    return tinaja, desayuno


@pytest.fixture
def cliente():
    return APIClient()


@pytest.fixture
def cliente_viajero(viajero):
    c = APIClient()
    c.force_authenticate(viajero)
    return c


@pytest.fixture
def solicitud(sitio, adicionales, hoy):
    tinaja, desayuno = adicionales

    def _crear(inicio_en=10, noches=2, personas=2, **extra):
        inicio = hoy + timedelta(days=inicio_en)
        datos = {"modalidad_id": sitio.id, "fecha_inicio": inicio.isoformat(),
                 "fecha_fin": (inicio + timedelta(days=noches)).isoformat(),
                 "cantidad_personas": personas,
                 "adicionales": [{"id": tinaja.id, "cantidad": 1},
                                 {"id": desayuno.id, "cantidad": 1}],
                 "acepta_politica_cancelacion": True}
        datos.update(extra)
        return datos
    return _crear


@pytest.fixture
def otro_emprendedor(db):
    return Usuario.objects.create_user("emp2@test.cl", CLAVE, nombre="Otro Emp",
                                       rol="EMPRENDEDOR")


@pytest.fixture
def cliente_emprendedor(emprendedor):
    c = APIClient()
    c.force_authenticate(emprendedor)
    return c
