"""Catálogo público: CP-01, CP-11, CP-21, CP-31."""
from datetime import timedelta

import pytest
from django.utils import timezone
from rest_framework.test import APIClient

from apps.catalogo.alta import registrar_emprendimiento
from apps.catalogo.models import Disponibilidad, Modalidad
from apps.usuarios.models import Usuario

pytestmark = pytest.mark.django_db


@pytest.fixture
def datos():
    emp_u = Usuario.objects.create_user("e@t.cl", "Clave.Segura.2026", nombre="E",
                                        rol="EMPRENDEDOR")
    a = registrar_emprendimiento(emprendedor=emp_u, nombre="Cabañas A", descripcion="x",
                                      tipo="ALOJAMIENTO", categoria="CABANAS",
                                      comuna="SANTA_JUANA", estado="PUBLICADO",
                                      direccion_exacta="Secreto 123", latitud=-37.1)
    b = registrar_emprendimiento(emprendedor=emp_u, nombre="Camping B", descripcion="x",
                                      tipo="ALOJAMIENTO", categoria="CAMPING",
                                      comuna="SANTA_JUANA", estado="BORRADOR")
    m1 = Modalidad.objects.create(emprendimiento=a, nombre="2p", precio=40000,
                                  tipo_precio="POR_NOCHE", capacidad_maxima=2)
    Modalidad.objects.create(emprendimiento=a, nombre="6p", precio=80000,
                             tipo_precio="POR_NOCHE", capacidad_maxima=6)
    return a, b, m1


def test_cp01_solo_publicados_de_la_comuna(datos):
    r = APIClient().get("/api/reservas/v1/emprendimientos/", {"comuna": "SANTA_JUANA"})
    assert [e["nombre"] for e in r.data["results"]] == ["Cabañas A"]
    assert r.data["results"][0]["precio_desde"] == 40000


def test_cp31_nuevo_en_biotour(datos):
    r = APIClient().get("/api/reservas/v1/emprendimientos/")
    assert r.data["results"][0]["calificacion"]["rango"] == "Nuevo en BioTour"


def test_filtro_personas_y_precio_misma_modalidad(datos):
    c = APIClient()
    assert c.get("/api/reservas/v1/emprendimientos/", {"personas": 5}).data["count"] == 1
    # 5 personas solo caben en la de 80.000: con precio máx 50.000 no aparece
    assert c.get("/api/reservas/v1/emprendimientos/",
                 {"personas": 5, "precio_max": 50000}).data["count"] == 0


def test_cp11_filtro_fechas_alguna_modalidad_libre(datos):
    a, _, m1 = datos
    hoy = timezone.localdate()
    inicio = hoy + timedelta(days=5)
    Disponibilidad.objects.create(modalidad=m1, fecha=inicio, estado="BLOQUEADA")
    c = APIClient()
    params = {"fecha_inicio": inicio.isoformat(),
              "fecha_fin": (inicio + timedelta(days=1)).isoformat()}
    assert c.get("/api/reservas/v1/emprendimientos/", params).data["count"] == 1  # la de 6p está libre
    Disponibilidad.objects.create(modalidad=a.modalidades.get(nombre="6p"), fecha=inicio,
                                  estado="BLOQUEADA")
    assert c.get("/api/reservas/v1/emprendimientos/", params).data["count"] == 0


def test_cp21_ficha_publica_sin_datos_privados(datos):
    a, b, _ = datos
    r = APIClient().get(f"/api/reservas/v1/emprendimientos/{a.id}/")
    texto = str(r.data)
    assert r.status_code == 200
    assert "Secreto 123" not in texto and "latitud" not in r.data
    assert APIClient().get(f"/api/reservas/v1/emprendimientos/{b.id}/").status_code == 404


def test_catalogos(datos):
    r = APIClient().get("/api/reservas/v1/catalogos/")
    assert len(r.data["comunas"]) == 33 and len(r.data["politicas"]) == 3
