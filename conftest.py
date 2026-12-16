import pytest


@pytest.fixture(autouse=True)
def limpiar_cache():
    """El throttling (5/min) guarda contadores en caché: se limpian entre pruebas."""
    from django.core.cache import cache

    cache.clear()
    yield
    cache.clear()
