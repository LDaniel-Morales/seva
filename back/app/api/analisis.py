from fastapi import APIRouter, HTTPException, status

from app.core.dependencias import BaseActual, SesionDB, UsuarioActual
from app.motor import HechosInvalidos
from app.schemas.analisis import AnalisisCrear, AnalisisLeer, AnalisisResponder
from app.services.analisis import (
    AnalisisCompleto,
    AnalisisNoEncontrado,
    crear_analisis,
    obtener_analisis,
    responder_analisis,
)

router = APIRouter(prefix="/analisis", tags=["análisis"])


def _datos_invalidos(error: HechosInvalidos) -> HTTPException:
    return HTTPException(
        status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
        detail="Revisa los datos: " + "; ".join(error.errores) + ".",
    )


def _no_encontrado() -> HTTPException:
    return HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="El análisis no existe.")


@router.post("", status_code=status.HTTP_201_CREATED)
def crear(
    datos: AnalisisCrear, usuario: UsuarioActual, sesion: SesionDB, base: BaseActual
) -> AnalisisLeer:
    try:
        analisis = crear_analisis(sesion, base, usuario, datos)
    except HechosInvalidos as error:
        raise _datos_invalidos(error) from error
    return AnalisisLeer.model_validate(analisis)


@router.get("/{analisis_id}")
def obtener(analisis_id: int, usuario: UsuarioActual, sesion: SesionDB) -> AnalisisLeer:
    try:
        return AnalisisLeer.model_validate(obtener_analisis(sesion, usuario, analisis_id))
    except AnalisisNoEncontrado as error:
        raise _no_encontrado() from error


@router.patch("/{analisis_id}")
def responder(
    analisis_id: int,
    datos: AnalisisResponder,
    usuario: UsuarioActual,
    sesion: SesionDB,
    base: BaseActual,
) -> AnalisisLeer:
    try:
        analisis = obtener_analisis(sesion, usuario, analisis_id)
        analisis = responder_analisis(sesion, base, analisis, datos.respuestas)
    except AnalisisNoEncontrado as error:
        raise _no_encontrado() from error
    except AnalisisCompleto as error:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="El análisis está completo y ya no se puede modificar. Crea un análisis nuevo.",
        ) from error
    except HechosInvalidos as error:
        raise _datos_invalidos(error) from error
    return AnalisisLeer.model_validate(analisis)
