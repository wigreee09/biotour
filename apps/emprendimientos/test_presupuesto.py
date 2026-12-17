"""Presupuesto, «¿Qué buscan?» y ficha para quien aún no inicia sesión."""
import pytest

from apps.afiliacion.models import Plan
from apps.catalogo.alta import registrar_emprendimiento
from apps.catalogos.models import Interes
from apps.emprendimientos.busqueda import buscar
from apps.emprendimientos.descubrir import recomendar
from apps.emprendimientos.precios import con_precio_y_rango
from apps.membresias.servicios import iniciar_prueba_gratis

pytestmark = pytest.mark.django_db


@pytest.fixture
def publicado(camping, sitio):
    """Camping con un sitio de 12.000 por persona / noche y su membresía vigente."""
    iniciar_prueba_gratis(camping, Plan.objects.get(codigo="P1"))
    camping.recalcular_precio_desde()
    return camping


@pytest.fixture
def informal(emprendedor):
    return registrar_emprendimiento(emprendedor=emprendedor, nombre="Cabalgatas", categoria="CABALGATA", comuna="ANTUCO",
                                    whatsapp="+56 9 8123 4567", estado="PUBLICADO")


def test_presupuesto_descarta_lo_mas_caro_y_conserva_lo_que_no_tiene_precio(publicado, sitio, informal):
    assert set(buscar(presupuesto=30000)) == {publicado, informal}
    sitio.precio = 90000
    sitio.save()
    publicado.recalcular_precio_desde()
    assert set(buscar(presupuesto=80000)) == {informal}
    assert set(buscar(presupuesto=90000)) == set(buscar()) == {publicado, informal}


def test_buscador_filtra_y_muestra_el_precio(client, publicado, informal):
    pagina = client.get("/emprendimientos/?presupuesto=30000").content.decode()
    assert "<strong>$12.000</strong> por persona / noche" in pagina and informal.nombre in pagina
    assert client.get("/emprendimientos/?presupuesto=otro").status_code == 200


def test_descubrir_filtra_por_tipo_y_presupuesto(client, publicado, informal):
    naturaleza = Interes.objects.get(nombre="Naturaleza")
    publicado.intereses.add(naturaleza)
    informal.intereses.add(naturaleza)
    assert recomendar([naturaleza], tipo="ALOJAMIENTO") == [publicado]
    assert recomendar([naturaleza], tipo="EXPERIENCIA") == [informal]
    assert recomendar([naturaleza], presupuesto_max=5000) == [informal]
    r = client.get(f"/emprendimientos/descubrir/?personas=2&tipo=ALOJAMIENTO&presupuesto_max=&intereses={naturaleza.pk}")
    assert publicado.nombre in r.content.decode() and informal.nombre not in r.content.decode()


def test_un_informal_no_publica_precio(informal):
    informal.precio_desde = 10000  # aunque quedara un precio de cuando era formal
    assert con_precio_y_rango([informal])[0].precio is None


def test_ficha_sin_sesion_lleva_a_ingresar_y_vuelve_a_la_modalidad(client, publicado, sitio, viajero):
    destino = f"/app/emprendimientos/{publicado.pk}?modalidad={sitio.pk}"
    pagina = client.get(f"/emprendimientos/{publicado.pk}/").content.decode()
    ingreso = f"/cuenta/ingresar/?next=/app/emprendimientos/{publicado.pk}%3Fmodalidad%3D{sitio.pk}"
    assert ingreso in pagina and f"/cuenta/registro/?next=/app/emprendimientos/{publicado.pk}" in pagina
    r = client.get(ingreso)
    assert r.context["next"] == destino
    client.force_login(viajero)
    pagina = client.get(f"/emprendimientos/{publicado.pk}/").content.decode()
    assert f'href="{destino}"' in pagina and "necesitas una cuenta" not in pagina


def test_ficha_formal_sin_modalidades_avisa_que_esta_en_preparacion(client, camping):
    iniciar_prueba_gratis(camping, Plan.objects.get(codigo="P1"))
    assert "está terminando de cargar" in client.get(f"/emprendimientos/{camping.pk}/").content.decode()
