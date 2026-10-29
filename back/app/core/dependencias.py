from collections.abc import Callable
from typing import Annotated

import jwt
from fastapi import Depends, HTTPException, Request, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.core.db import get_db
from app.core.seguridad import leer_token
from app.models import Rol, Usuario
from app.motor import BaseConocimiento

_bearer = HTTPBearer(auto_error=False)

SesionDB = Annotated[Session, Depends(get_db)]


def base_conocimiento(request: Request) -> BaseConocimiento:
    return request.app.state.base


BaseActual = Annotated[BaseConocimiento, Depends(base_conocimiento)]


def _no_autenticado(detalle: str) -> HTTPException:
    return HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail=detalle,
        headers={"WWW-Authenticate": "Bearer"},
    )


def usuario_actual(
    request: Request,
    sesion: SesionDB,
    credenciales: Annotated[HTTPAuthorizationCredentials | None, Depends(_bearer)],
) -> Usuario:
    if credenciales is None:
        raise _no_autenticado("Inicia sesión para continuar.")
    try:
        contenido = leer_token(credenciales.credentials, request.app.state.settings.jwt_secreto)
        usuario_id = int(contenido["sub"])
    except (jwt.InvalidTokenError, KeyError, ValueError) as error:
        raise _no_autenticado("La sesión no es válida o expiró.") from error
    usuario = sesion.get(Usuario, usuario_id)
    # Un usuario desactivado pierde el acceso aunque su token no haya expirado.
    if usuario is None or not usuario.activo:
        raise _no_autenticado("La sesión no es válida o expiró.")
    return usuario


UsuarioActual = Annotated[Usuario, Depends(usuario_actual)]


def requiere_rol(*roles: Rol) -> Callable[[Usuario], Usuario]:
    def verificar(usuario: UsuarioActual) -> Usuario:
        if usuario.rol not in roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="No tienes permiso para realizar esta acción.",
            )
        return usuario

    return verificar
