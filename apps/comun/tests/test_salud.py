from unittest import mock

import pytest
from django.urls import reverse
from rest_framework.test import APIClient


@pytest.mark.django_db
def test_salud_responde_ok():
    datos = APIClient().get(reverse("salud")).json()
    assert datos["ok"] is True and datos["mysql"]["ok"] is True


@pytest.mark.django_db
def test_salud_responde_503_si_mysql_falla():
    with mock.patch("apps.comun.views.connection.cursor", side_effect=RuntimeError("caída")):
        respuesta = APIClient().get(reverse("salud"))
    assert respuesta.status_code == 503
    assert respuesta.json()["mysql"] == {"ok": False, "error": "RuntimeError"}


@pytest.mark.django_db
def test_documentacion_api_disponible():
    assert APIClient().get("/api/docs/").status_code == 200
    assert APIClient().get("/api/schema/").status_code == 200
