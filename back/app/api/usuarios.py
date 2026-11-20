from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status

from app.core.dependencias import SesionDB, requiere_rol
from app.models import Rol, Usuario
from app.schemas.usuario import UsuarioActualizar, UsuarioCrear, UsuarioLeer, UsuarioListado
from app.services.usuarios import (
    CambioPropioNoPermitido,
    ContrasenaInvalida,
    CorreoDuplicado,
    CorreoInvalido,
    UsuarioNoEncontrado,
    actualizar_usuario,
    crear_usuario,
    listar_usuarios,
    valoraciones_por_usuario,
)

# No hay ruta para borrar: un usuario se desactiva para conservar su historial de análisis.
router = APIRouter(prefix="/usuarios", tags=["usuarios"])

Admin = Annotated[Usuario, Depends(requiere_rol(Rol.admin))]


@router.get("")
def listar(_: Admin, sesion: SesionDB) -> list[UsuarioListado]:
    conteos = valoraciones_por_usuario(sesion)
    return [
        UsuarioListado(
            **UsuarioLeer.model_validate(usuario).model_dump(),
            valoraciones=conteos.get(usuario.id, 0),
        )
        for usuario in listar_usuarios(sesion)
    ]


@router.post("", status_code=status.HTTP_201_CREATED)
def crear(datos: UsuarioCrear, _: Admin, sesion: SesionDB) -> UsuarioLeer:
    try:
        usuario = crear_usuario(sesion, datos.nombre, datos.correo, datos.contrasena, datos.rol)
    except CorreoDuplicado as error:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(error)) from error
    except (CorreoInvalido, ContrasenaInvalida) as error:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT, detail=str(error)
        ) from error
    return UsuarioLeer.model_validate(usuario)


@router.patch("/{usuario_id}")
def actualizar(
    usuario_id: int, datos: UsuarioActualizar, admin: Admin, sesion: SesionDB
) -> UsuarioLeer:
    try:
        usuario = actualizar_usuario(
            sesion, admin, usuario_id, **datos.model_dump(exclude_unset=True)
        )
    except UsuarioNoEncontrado as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="El usuario no existe."
        ) from error
    except CambioPropioNoPermitido as error:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(error)) from error
    return UsuarioLeer.model_validate(usuario)
