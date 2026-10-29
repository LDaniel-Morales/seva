from datetime import date
from typing import Annotated

from fastapi import APIRouter, HTTPException, Query, status

from app.core.dependencias import BaseActual, SesionDB, UsuarioActual
from app.models import Analisis, EstadoAnalisis
from app.motor import HechosInvalidos
from app.schemas.analisis import (
    AnalisisCrear,
    AnalisisLeer,
    AnalisisResponder,
    AnalisisResumen,
    PaginaAnalisis,
)
from app.services.analisis import (
    AnalisisCompleto,
    AnalisisNoEncontrado,
    FiltrosHistorial,
    crear_analisis,
    listar_analisis,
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


def resumir(analisis: Analisis) -> AnalisisResumen:
    factura = analisis.entrada["factura"]
    return AnalisisResumen(
        id=analisis.id,
        usuario_id=analisis.usuario_id,
        usuario_nombre=analisis.usuario.nombre,
        estado=analisis.estado,
        metodo_sugerido=analisis.metodo_sugerido,
        valor_aduana_mxn=analisis.valor_aduana_mxn,
        precio_total=factura["precio_total"],
        moneda=factura["moneda"],
        incoterm=factura["incoterm"],
        version_base=analisis.version_base,
        creado_en=analisis.creado_en,
        actualizado_en=analisis.actualizado_en,
    )


@router.get("")
def listar(
    usuario: UsuarioActual,
    sesion: SesionDB,
    pagina: Annotated[int, Query(ge=1)] = 1,
    tamano: Annotated[int, Query(ge=1, le=100)] = 20,
    desde: date | None = None,
    hasta: date | None = None,
    metodo: Annotated[int | None, Query(ge=1, le=6)] = None,
    estado: EstadoAnalisis | None = None,
    usuario_id: int | None = None,
) -> PaginaAnalisis:
    """Historial: un aduanero ve los suyos; el admin, todos o los de `usuario_id`."""
    filtros = FiltrosHistorial(desde, hasta, metodo, estado, usuario_id)
    elementos, total = listar_analisis(sesion, usuario, filtros, pagina, tamano)
    return PaginaAnalisis(
        elementos=[resumir(analisis) for analisis in elementos],
        total=total,
        pagina=pagina,
        tamano=tamano,
    )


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
