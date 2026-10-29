import pytest
from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session

from app.core.config import Settings
from app.models import Rol, Usuario
from app.scripts.crear_admin import main

ENTORNO = {
    "SEVA_ADMIN_NOMBRE": "Administración SEVA",
    "SEVA_ADMIN_CORREO": "Admin@SEVA.mx",
    "SEVA_ADMIN_CONTRASENA": "contrasena-del-admin",
}


@pytest.fixture
def settings(tmp_path) -> Settings:
    return Settings(database_url=f"sqlite:///{tmp_path / 'seva.db'}")


def usuarios(settings) -> list[Usuario]:
    engine = create_engine(settings.database_url)
    with Session(engine) as sesion:
        encontrados = sesion.scalars(select(Usuario)).all()
    engine.dispose()
    return encontrados


def sin_consola(_mensaje):
    raise AssertionError("no debía pedir datos por consola")


def test_crea_el_admin_desde_variables_de_entorno(settings, capsys):
    assert main(settings, ENTORNO, sin_consola, sin_consola) == 0

    [admin] = usuarios(settings)
    assert admin.rol == Rol.admin
    assert admin.correo == "admin@seva.mx"
    assert "Admin creado" in capsys.readouterr().out


def test_pide_por_consola_los_datos_faltantes(settings):
    respuestas = iter(["Ana Admin", "ana@seva.mx"])
    contrasenas = iter(["contrasena-segura", "contrasena-segura"])

    codigo = main(settings, {}, lambda _: next(respuestas), lambda _: next(contrasenas))

    assert codigo == 0
    assert usuarios(settings)[0].nombre == "Ana Admin"


def test_rechaza_contrasenas_que_no_coinciden(settings, capsys):
    contrasenas = iter(["contrasena-segura", "otra-contrasena"])
    entorno = {k: v for k, v in ENTORNO.items() if k != "SEVA_ADMIN_CONTRASENA"}

    assert main(settings, entorno, sin_consola, lambda _: next(contrasenas)) == 1
    assert "no coinciden" in capsys.readouterr().err


def test_rechaza_un_correo_existente(settings, capsys):
    main(settings, ENTORNO, sin_consola, sin_consola)

    assert main(settings, ENTORNO, sin_consola, sin_consola) == 1
    assert "Ya existe" in capsys.readouterr().err
    assert len(usuarios(settings)) == 1


def test_rechaza_una_contrasena_corta(settings, capsys):
    entorno = ENTORNO | {"SEVA_ADMIN_CONTRASENA": "corta"}

    assert main(settings, entorno, sin_consola, sin_consola) == 1
    assert "al menos 8" in capsys.readouterr().err


@pytest.mark.parametrize("correo", ["sin-arroba", "admin@seva.local"])
def test_rechaza_un_correo_que_no_podria_iniciar_sesion(settings, capsys, correo):
    entorno = ENTORNO | {"SEVA_ADMIN_CORREO": correo}

    assert main(settings, entorno, sin_consola, sin_consola) == 1
    assert "no es válido" in capsys.readouterr().err
    assert usuarios(settings) == []
