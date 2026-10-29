import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.core.config import Settings
from app.core.db import Base, crear_engine
from app.main import crear_app
from app.motor.base import cargar_base

SECRETO_PRUEBAS = "secreto-de-pruebas-con-mas-de-treinta-y-dos-caracteres"


@pytest.fixture
def settings() -> Settings:
    # Cada prueba usa su propia base de datos en memoria.
    return Settings(database_url="sqlite://", jwt_secreto=SECRETO_PRUEBAS)


@pytest.fixture
def client(settings):
    # El bloque with ejecuta el lifespan: carga la base de conocimiento y crea las tablas.
    with TestClient(crear_app(settings)) as cliente:
        yield cliente


@pytest.fixture
def sesion():
    engine = crear_engine("sqlite://")
    Base.metadata.create_all(engine)
    with Session(engine, expire_on_commit=False) as sesion:
        yield sesion
    engine.dispose()


@pytest.fixture(scope="session")
def base_real():
    return cargar_base(Settings().ruta_base_conocimiento)
