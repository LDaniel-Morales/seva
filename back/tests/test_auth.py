from typing import Annotated

import pytest
from fastapi import Depends
from fastapi.testclient import TestClient

from app.core.config import Settings
from app.core.dependencias import requiere_rol
from app.core.seguridad import crear_token
from app.main import crear_app
from app.models import Rol, Usuario
from app.services.usuarios import crear_usuario
from tests.conftest import SECRETO_PRUEBAS

CONTRASENA = "contrasena-segura"


@pytest.fixture
def registrar(client):
    def _registrar(correo="ana@seva.mx", rol=Rol.aduanero, activo=True) -> Usuario:
        with client.app.state.sesiones() as sesion:
            usuario = crear_usuario(sesion, "Ana Pérez", correo, CONTRASENA, rol)
            usuario.activo = activo
            sesion.commit()
            return usuario

    return _registrar


def login(client, correo="ana@seva.mx", contrasena=CONTRASENA):
    return client.post("/auth/login", json={"correo": correo, "contrasena": contrasena})


def encabezado(token: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {token}"}


def test_login_devuelve_token_y_usuario(client, registrar):
    registrar()

    respuesta = login(client)

    assert respuesta.status_code == 200
    cuerpo = respuesta.json()
    assert cuerpo["token_type"] == "bearer"
    assert cuerpo["usuario"]["correo"] == "ana@seva.mx"
    assert cuerpo["usuario"]["rol"] == "aduanero"
    assert "hash_contrasena" not in cuerpo["usuario"]


def test_login_no_distingue_mayusculas_en_el_correo(client, registrar):
    registrar()

    assert login(client, correo="  ANA@Seva.MX ").status_code == 200


@pytest.mark.parametrize(
    ("correo", "contrasena"),
    [("ana@seva.mx", "otra-contrasena"), ("nadie@seva.mx", CONTRASENA)],
)
def test_credenciales_incorrectas_dan_el_mismo_mensaje(client, registrar, correo, contrasena):
    registrar()

    respuesta = login(client, correo, contrasena)

    assert respuesta.status_code == 401
    assert respuesta.json()["detail"] == "Correo o contraseña incorrectos."


def test_un_usuario_desactivado_no_inicia_sesion(client, registrar):
    registrar(activo=False)

    respuesta = login(client)

    assert respuesta.status_code == 403
    assert "desactivado" in respuesta.json()["detail"]


def test_yo_devuelve_al_usuario_del_token(client, registrar):
    registrar()
    token = login(client).json()["access_token"]

    respuesta = client.get("/auth/yo", headers=encabezado(token))

    assert respuesta.status_code == 200
    assert respuesta.json()["nombre"] == "Ana Pérez"


def test_yo_sin_token_responde_401(client):
    respuesta = client.get("/auth/yo")

    assert respuesta.status_code == 401
    assert respuesta.headers["www-authenticate"] == "Bearer"


@pytest.mark.parametrize(
    "token",
    [
        "no-es-un-jwt",
        crear_token(1, "aduanero", "otro-secreto-con-mas-de-treinta-y-dos-caracteres", 60),
        crear_token(1, "aduanero", SECRETO_PRUEBAS, -1),
    ],
    ids=["mal-formado", "otra-firma", "expirado"],
)
def test_tokens_invalidos_responden_401(client, registrar, token):
    registrar()

    assert client.get("/auth/yo", headers=encabezado(token)).status_code == 401


def test_desactivar_al_usuario_invalida_su_token(client, registrar):
    usuario = registrar()
    token = login(client).json()["access_token"]
    with client.app.state.sesiones() as sesion:
        sesion.get(Usuario, usuario.id).activo = False
        sesion.commit()

    assert client.get("/auth/yo", headers=encabezado(token)).status_code == 401


def test_requiere_rol_limita_por_rol(settings):
    app = crear_app(settings)

    @app.get("/solo-admin")
    def solo_admin(usuario: Annotated[Usuario, Depends(requiere_rol(Rol.admin))]):
        return {"ok": True}

    with TestClient(app) as cliente, app.state.sesiones() as sesion:
        crear_usuario(sesion, "Admin", "admin@seva.mx", CONTRASENA, Rol.admin)
        crear_usuario(sesion, "Ana", "ana@seva.mx", CONTRASENA, Rol.aduanero)

        token_admin = login(cliente, "admin@seva.mx").json()["access_token"]
        token_aduanero = login(cliente, "ana@seva.mx").json()["access_token"]

        assert cliente.get("/solo-admin", headers=encabezado(token_admin)).status_code == 200
        respuesta = cliente.get("/solo-admin", headers=encabezado(token_aduanero))
        assert respuesta.status_code == 403


def test_la_app_no_arranca_sin_secreto():
    app = crear_app(Settings(database_url="sqlite://", jwt_secreto="corto"))

    with pytest.raises(RuntimeError, match="SEVA_JWT_SECRETO"), TestClient(app):
        pass


def test_la_contrasena_se_guarda_con_argon2(client, registrar):
    usuario = registrar()

    assert usuario.hash_contrasena.startswith("$argon2")
    assert CONTRASENA not in usuario.hash_contrasena
