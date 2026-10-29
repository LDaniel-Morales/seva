import pytest
from fastapi.testclient import TestClient

from app.core.config import Settings
from app.main import crear_app


@pytest.fixture
def settings() -> Settings:
    return Settings()


@pytest.fixture
def client(settings):
    # El bloque with ejecuta el lifespan: carga la base de conocimiento.
    with TestClient(crear_app(settings)) as cliente:
        yield cliente
