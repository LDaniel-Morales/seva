from datetime import date
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, status

from app.core.dependencias import BaseActual, SesionDB, UsuarioActual, requiere_rol
from app.models import EstadoAnalisis, Rol, Usuario
from app.motor import HechosInvalidos
from app.schemas.analisis import (
    AnalisisCrear,
    AnalisisLeer,
    AnalisisResponder,
    AnalisisResumen,
    EventoLeer,
    PaginaAnalisis,
)
from app.services.analisis import (
    AnalisisCompleto,
    AnalisisNoEncontrado,
    AnalisisSinTerminar,
    FiltrosHistorial,
    NoEsElAutor,
    bitacora,
    concluir_analisis,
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


@router.get("")
def listar(
    usuario: UsuarioActual,
    sesion: SesionDB,
    pagina: Annotated[int, Query(ge=1)] = 1,
    tamano: Annotated[int, Query(ge=1, le=100)] = 20,
    desde: date | None = None,
    hasta: date | None = None,
    metodo: Annotated[str | None, Query(pattern=r"^([1-6]|pendiente)$")] = None,
    estado: EstadoAnalisis | None = None,
    usuario_id: int | None = None,
    q: Annotated[str | None, Query(max_length=100)] = None,
) -> PaginaAnalisis:
    """Historial: un aduanero ve los suyos; el admin, todos o los de `usuario_id`.

    `q` busca en el folio, el RFC y la descripción; `metodo=pendiente`, los que no tienen método.
    """
    filtros = FiltrosHistorial(desde, hasta, metodo, estado, usuario_id, q)
    elementos, total = listar_analisis(sesion, usuario, filtros, pagina, tamano)
    return PaginaAnalisis(
        elementos=[AnalisisResumen.desde(analisis) for analisis in elementos],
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
        analisis = responder_analisis(sesion, base, analisis, datos.respuestas, usuario)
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


@router.post("/{analisis_id}/concluir")
def concluir(analisis_id: int, usuario: UsuarioActual, sesion: SesionDB) -> AnalisisLeer:
    """Guarda la valoración como concluida ("Guardar valoración"). Ya no podrá modificarse."""
    try:
        analisis = obtener_analisis(sesion, usuario, analisis_id)
        analisis = concluir_analisis(sesion, usuario, analisis)
    except AnalisisNoEncontrado as error:
        raise _no_encontrado() from error
    except NoEsElAutor as error:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Solo quien hizo la valoración puede guardarla como concluida.",
        ) from error
    except AnalisisCompleto as error:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT, detail="La valoración ya está concluida."
        ) from error
    except AnalisisSinTerminar as error:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Faltan preguntas por responder antes de guardar la valoración.",
        ) from error
    return AnalisisLeer.model_validate(analisis)


Admin = Annotated[Usuario, Depends(requiere_rol(Rol.admin))]


@router.get("/{analisis_id}/bitacora")
def ver_bitacora(analisis_id: int, admin: Admin, sesion: SesionDB) -> list[EventoLeer]:
    """Bitácora de la valoración (solo admin): quién hizo qué, cuándo y cómo."""
    try:
        analisis = obtener_analisis(sesion, admin, analisis_id)
    except AnalisisNoEncontrado as error:
        raise _no_encontrado() from error
    return [
        EventoLeer(
            creado_en=evento.creado_en,
            quien=evento.usuario.nombre if evento.usuario else "SEVA",
            que=evento.que,
            como=evento.como,
        )
        for evento in bitacora(analisis)
    ]
