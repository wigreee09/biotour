"""Un solo inicio de sesión: el del Portal (Django) entrega los tokens a React y se cierran juntos."""
import re

import pytest
from django.test import Client

from apps.cuentas.models import Usuario

pytestmark = pytest.mark.django_db
CLAVE = "Clave.Segura.2026"
API = "/api/reservas/v1"


def ingresar(correo, clave=CLAVE):
    """Inicia sesión en el Portal con CSRF activo, como un navegador (el Portal exige el correo verificado)."""
    Usuario.objects.filter(email=correo).update(correo_verificado=True)
    c = Client(enforce_csrf_checks=True)
    c.get("/cuenta/ingresar/")
    r = c.post("/cuenta/ingresar/", {"username": correo, "password": clave,
                                     "csrfmiddlewaretoken": c.cookies["csrftoken"].value})
    assert r.status_code == 302, r.content.decode()[:500]
    return c


def abrir_react(c):
    """Abre /app/, toma el token CSRF de la página y pide los JWT por el puente."""
    html = c.get("/app/").content.decode()
    csrf = re.search(r'name="csrf-token" content="([^"]+)"', html).group(1)
    r = c.post(f"{API}/auth/desde-sesion/", headers={"X-CSRFToken": csrf})
    assert r.status_code == 200, r.content
    return r.json()


def bearer(sesion):
    return {"headers": {"Authorization": f"Bearer {sesion['access']}"}}


def test_react_recibe_la_sesion_del_portal_sin_segundo_login(viajero):
    sesion = abrir_react(ingresar("v@test.cl"))
    assert sesion["usuario"]["rol"] == "VIAJERO" and sesion["usuario"]["email"] == "v@test.cl"


def test_puente_exige_sesion_y_csrf(viajero):
    anonimo = Client(enforce_csrf_checks=True)
    assert anonimo.post(f"{API}/auth/desde-sesion/").status_code == 403
    assert ingresar("v@test.cl").post(f"{API}/auth/desde-sesion/").status_code == 403  # sin token CSRF


def test_cerrar_sesion_en_el_portal_cierra_react(viajero):
    c = ingresar("v@test.cl")
    sesion = abrir_react(c)
    assert c.get(f"{API}/auth/me/", **bearer(sesion)).status_code == 200
    c.post("/cuenta/salir/", {"csrfmiddlewaretoken": c.cookies["csrftoken"].value})
    assert c.get(f"{API}/auth/me/", **bearer(sesion)).status_code == 401
    # ni siquiera renovando el token
    nuevo = c.post(f"{API}/auth/refresh/", {"refresh": sesion["refresh"]}, content_type="application/json")
    if nuevo.status_code == 200:
        assert c.get(f"{API}/auth/me/", **bearer(nuevo.json())).status_code == 401


def test_cerrar_sesion_en_react_cierra_el_portal(viajero):
    c = ingresar("v@test.cl")
    sesion = abrir_react(c)
    r = c.post(f"{API}/auth/logout/", {"refresh": sesion["refresh"]}, content_type="application/json",
               **bearer(sesion))
    assert r.status_code in (200, 204, 205)
    assert "_auth_user_id" not in c.session


def test_token_de_otra_persona_no_sirve_con_mi_sesion(viajero, otro_viajero):
    ajeno = abrir_react(ingresar("v2@test.cl"))
    assert ingresar("v@test.cl").get(f"{API}/auth/me/", **bearer(ajeno)).status_code == 401


def test_administrador_entra_a_react_y_su_rol_es_admin(db):
    Usuario.objects.create_superuser("jefa@test.cl", "Jefa", CLAVE)
    assert abrir_react(ingresar("jefa@test.cl"))["usuario"]["rol"] == "ADMIN"
