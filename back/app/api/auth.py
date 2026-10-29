from fastapi import APIRouter, HTTPException, Request, status

from app.core.dependencias import SesionDB, UsuarioActual
from app.core.seguridad import crear_token
from app.schemas.auth import LoginEntrada, Token
from app.schemas.usuario import UsuarioLeer
from app.services.usuarios import autenticar

router = APIRouter(prefix="/auth", tags=["autenticación"])


@router.post("/login")
def login(datos: LoginEntrada, sesion: SesionDB, request: Request) -> Token:
    usuario = autenticar(sesion, datos.correo, datos.contrasena)
    if usuario is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Correo o contraseña incorrectos.",
        )
    if not usuario.activo:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Tu usuario está desactivado. Contacta al administrador.",
        )
    settings = request.app.state.settings
    token = crear_token(usuario.id, usuario.rol, settings.jwt_secreto, settings.jwt_minutos)
    return Token(access_token=token, usuario=UsuarioLeer.model_validate(usuario))


@router.get("/yo")
def yo(usuario: UsuarioActual) -> UsuarioLeer:
    return UsuarioLeer.model_validate(usuario)
