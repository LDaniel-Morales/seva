"""Crea un usuario admin. Es la única forma de dar de alta al primer administrador.

Uso (desde back/):
    python -m app.scripts.crear_admin

Toma los datos de SEVA_ADMIN_NOMBRE, SEVA_ADMIN_CORREO y SEVA_ADMIN_CONTRASENA;
los que falten se piden por consola (la contraseña sin mostrarse y con confirmación).
"""

import getpass
import os
import sys
from collections.abc import Callable, Mapping

from sqlalchemy.orm import Session

from app import models  # noqa: F401  (registra los modelos en Base.metadata)
from app.core.config import Settings
from app.core.db import Base, crear_engine
from app.core.migraciones import migrar
from app.models import Rol
from app.services.usuarios import (
    ContrasenaInvalida,
    CorreoDuplicado,
    CorreoInvalido,
    crear_usuario,
)


class DatosInvalidos(ValueError):
    pass


def pedir_datos(
    entorno: Mapping[str, str],
    leer: Callable[[str], str] = input,
    leer_oculto: Callable[[str], str] = getpass.getpass,
) -> tuple[str, str, str]:
    nombre = entorno.get("SEVA_ADMIN_NOMBRE") or leer("Nombre: ")
    correo = entorno.get("SEVA_ADMIN_CORREO") or leer("Correo: ")
    contrasena = entorno.get("SEVA_ADMIN_CONTRASENA")
    if not contrasena:
        contrasena = leer_oculto("Contraseña: ")
        if leer_oculto("Confirma la contraseña: ") != contrasena:
            raise DatosInvalidos("Las contraseñas no coinciden.")
    if not nombre.strip() or not correo.strip():
        raise DatosInvalidos("El nombre y el correo son obligatorios.")
    return nombre, correo, contrasena


def main(
    settings: Settings | None = None,
    entorno: Mapping[str, str] = os.environ,
    leer: Callable[[str], str] = input,
    leer_oculto: Callable[[str], str] = getpass.getpass,
) -> int:
    settings = settings or Settings()
    try:
        nombre, correo, contrasena = pedir_datos(entorno, leer, leer_oculto)
    except DatosInvalidos as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1

    engine = crear_engine(settings.database_url)
    Base.metadata.create_all(engine)
    migrar(engine)
    try:
        with Session(engine) as sesion:
            usuario = crear_usuario(sesion, nombre, correo, contrasena, Rol.admin)
            print(f"Admin creado: {usuario.nombre} <{usuario.correo}>")
    except (CorreoDuplicado, CorreoInvalido, ContrasenaInvalida) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1
    finally:
        engine.dispose()
    return 0


if __name__ == "__main__":
    sys.exit(main())
