import pytest
from django.contrib.auth import get_user_model


@pytest.mark.django_db
def test_correo_es_login_y_se_guarda_en_minusculas():
    Usuario = get_user_model()
    u = Usuario.objects.create_user("Ana.Viajera@Correo.CL", "ClaveSegura123", nombre="Ana")
    assert u.email == "ana.viajera@correo.cl"
    assert u.rol == Usuario.Rol.VIAJERO
    assert u.check_password("ClaveSegura123")
    assert Usuario.USERNAME_FIELD == "email"


@pytest.mark.django_db
def test_superusuario_es_admin():
    Usuario = get_user_model()
    admin = Usuario.objects.create_superuser("admin@biotour.cl", "ClaveSegura123")
    assert admin.rol == Usuario.Rol.ADMIN
    assert admin.is_staff and admin.is_superuser
