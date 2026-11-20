import json
from datetime import UTC, datetime

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.core.config import RAIZ_REPO, Settings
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


@pytest.fixture
def con_sesion(client):
    """Crea un usuario y devuelve (usuario, encabezados con su token)."""
    from app.models import Rol
    from app.services.usuarios import crear_usuario

    def _con_sesion(correo="ana@seva.mx", rol=Rol.aduanero):
        with client.app.state.sesiones() as sesion:
            usuario = crear_usuario(sesion, correo.split("@")[0], correo, "contrasena-segura", rol)
        respuesta = client.post(
            "/auth/login", json={"correo": correo, "contrasena": "contrasena-segura"}
        )
        return usuario, {"Authorization": f"Bearer {respuesta.json()['access_token']}"}

    return _con_sesion


@pytest.fixture
def escenario(client, con_sesion):
    """Ana tiene un borrador y dos completos (método 1); Luis, un borrador."""
    from app.models import Analisis, Rol

    caso = json.loads((RAIZ_REPO / "data" / "casos" / "air-power-italcer.json").read_text("utf-8"))
    factura, respuestas_completas = caso["entrada"]["factura"], caso["entrada"]["respuestas"]
    ana, encabezados_ana = con_sesion("ana@seva.mx")
    luis, encabezados_luis = con_sesion("luis@seva.mx")
    _, encabezados_admin = con_sesion("admin@seva.mx", Rol.admin)

    def crear(encabezados, respuestas=None):
        cuerpo = {"factura": factura, "respuestas": respuestas or {}}
        analisis_id = client.post("/analisis", json=cuerpo, headers=encabezados).json()["id"]
        if respuestas:
            # Con todas las respuestas, el usuario la guarda como concluida.
            client.post(f"/analisis/{analisis_id}/concluir", headers=encabezados)
        return analisis_id

    ids = {
        "ana_borrador": crear(encabezados_ana),
        "ana_completo_1": crear(encabezados_ana, respuestas_completas),
        "ana_completo_2": crear(encabezados_ana, respuestas_completas),
        "luis_borrador": crear(encabezados_luis),
    }
    # El primer análisis de Ana se fecha en septiembre para probar los filtros de fecha.
    with client.app.state.sesiones() as sesion:
        sesion.get(Analisis, ids["ana_borrador"]).creado_en = datetime(2026, 9, 15, 12, tzinfo=UTC)
        sesion.commit()
    return {
        "ids": ids,
        "ana": (ana, encabezados_ana),
        "luis": (luis, encabezados_luis),
        "admin": encabezados_admin,
    }
