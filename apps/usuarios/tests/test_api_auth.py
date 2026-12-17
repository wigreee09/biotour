"""Autenticación: CP-04, CP-06, CP-14, CP-15, CP-18, CP-23."""
import re

import pytest
from rest_framework.test import APIClient

from apps.usuarios.models import PerfilEmprendedor, Usuario

pytestmark = pytest.mark.django_db
CLAVE = "Clave.Segura.2026"
REGISTRO = {"nombre": "Ana Pérez", "email": "ana@test.cl", "password": CLAVE, "password2": CLAVE,
            "declara_mayor_edad": True, "acepta_terminos": True, "acepta_privacidad": True,
            "terminos_version": "1.0"}


def test_registro_viajero_confirma_su_correo_y_login(mailoutbox):
    c = APIClient()
    r = c.post("/api/reservas/v1/auth/registro/", REGISTRO, format="json")
    assert r.status_code == 201 and r.data["usuario"]["rol"] == "VIAJERO"
    assert r.data["requiere_confirmar_correo"] and r.data["correo_enviado"] and "access" not in r.data
    u = Usuario.objects.get(email="ana@test.cl")
    assert u.terminos_version == "1.0" and u.declara_mayor_edad
    # Igual que en el Portal: sin confirmar el correo no hay acceso.
    r = c.post("/api/reservas/v1/auth/login/", {"email": "ana@test.cl", "password": CLAVE})
    assert r.status_code == 403 and r.data["codigo"] == "correo_no_verificado" and "access" not in r.data
    enlace = re.search(r"/cuenta/verificar/\S+/", mailoutbox[0].body).group(0)
    assert c.get(enlace).status_code == 200
    r = c.post("/api/reservas/v1/auth/login/", {"email": "ANA@test.cl", "password": CLAVE})
    assert r.status_code == 200 and "access" in r.data


@pytest.mark.parametrize("campo", ["declara_mayor_edad", "acepta_terminos", "acepta_privacidad"])
def test_cp23_registro_sin_casillas_400(campo):
    r = APIClient().post("/api/reservas/v1/auth/registro/", {**REGISTRO, campo: False}, format="json")
    assert r.status_code == 400 and campo in r.data["detalle"]


def test_login_incorrecto_mensaje_generico():
    r = APIClient().post("/api/reservas/v1/auth/login/", {"email": "no@x.cl", "password": "x"})
    assert r.status_code == 401 and r.data["error"] == "Correo o contraseña incorrectos."


def test_cp04_bloqueado_con_motivo_y_cp15_sesion_abierta():
    u = Usuario.objects.create_user("b@test.cl", CLAVE, nombre="B", correo_verificado=True)
    c = APIClient()
    access = c.post("/api/reservas/v1/auth/login/", {"email": "b@test.cl", "password": CLAVE}).data["access"]
    u.bloqueado, u.motivo_bloqueo = True, "Reseñas falsas"
    u.save()
    r = c.post("/api/reservas/v1/auth/login/", {"email": "b@test.cl", "password": CLAVE})
    assert r.status_code == 403 and r.data["detalle"]["motivo"] == ["Reseñas falsas"]
    c.credentials(HTTP_AUTHORIZATION=f"Bearer {access}")
    assert c.get("/api/reservas/v1/auth/me/").status_code == 401


def test_cp14_throttling_login():
    c = APIClient()
    codigos = [c.post("/api/reservas/v1/auth/login/", {"email": "x@x.cl", "password": "x"}).status_code
               for _ in range(6)]
    assert codigos[-1] == 429


def test_cp18_logout_invalida_refresh():
    Usuario.objects.create_user("l@test.cl", CLAVE, nombre="L", correo_verificado=True)
    c = APIClient()
    tok = c.post("/api/reservas/v1/auth/login/", {"email": "l@test.cl", "password": CLAVE}).data
    c.credentials(HTTP_AUTHORIZATION=f"Bearer {tok['access']}")
    c.post("/api/reservas/v1/auth/logout/", {"refresh": tok["refresh"]})
    assert c.post("/api/reservas/v1/auth/refresh/", {"refresh": tok["refresh"]}).status_code == 401


def test_cp06_primer_ingreso_prestador():
    u = Usuario.objects.create_user("p@test.cl", "Temporal.12345", nombre="Pedro",
                                    rol="EMPRENDEDOR", debe_cambiar_password=True)
    PerfilEmprendedor.objects.create(usuario=u, razon_social="P", telefono_contacto="1",
                                     correo_contacto="p@test.cl")
    c = APIClient()
    datos = c.post("/api/reservas/v1/auth/login/", {"email": "p@test.cl", "password": "Temporal.12345"}).data
    assert datos["usuario"]["debe_cambiar_password"]
    assert datos["usuario"]["requiere_aceptar_terminos"]
    assert datos["usuario"]["requiere_compromiso_calidad"]
    c.credentials(HTTP_AUTHORIZATION=f"Bearer {datos['access']}")
    nuevos = c.post("/api/reservas/v1/auth/cambiar-password/", {"actual": "Temporal.12345",
                    "nueva": CLAVE, "nueva2": CLAVE}).data
    c.credentials(HTTP_AUTHORIZATION=f"Bearer {nuevos['access']}")
    c.post("/api/reservas/v1/auth/aceptar-terminos/", {"tipo": "prestador", "version": "1.0"})
    final = c.post("/api/reservas/v1/auth/compromiso-calidad/", {"acepta": True}, format="json").data
    assert not final["debe_cambiar_password"]
    assert not final["requiere_aceptar_terminos"]
    assert not final["requiere_compromiso_calidad"]
