"""Análisis de valoración: crear, contestar preguntas pendientes y consultar.

La entrada (factura y respuestas) se guarda tal como llegó y el motor se vuelve a ejecutar
completo con cada respuesta. Un análisis completo es inmutable: si cambian los datos se crea
uno nuevo, para saber qué versión de las reglas produjo cada resultado.
"""

from dataclasses import dataclass
from datetime import UTC, date, datetime, time, timedelta
from decimal import Decimal
from typing import Any

from sqlalchemy import Select, func, select
from sqlalchemy.orm import Session, joinedload

from app.models import Analisis, EstadoAnalisis, Rol, Usuario
from app.motor import BaseConocimiento, HechosInvalidos, analizar
from app.schemas.analisis import AnalisisCrear


class AnalisisNoEncontrado(LookupError):
    pass


class AnalisisCompleto(ValueError):
    pass


def crear_analisis(
    sesion: Session, base: BaseConocimiento, usuario: Usuario, datos: AnalisisCrear
) -> Analisis:
    entrada = datos.model_dump(mode="json", exclude_none=True)
    _validar_respuestas(base, entrada["respuestas"])
    analisis = Analisis(usuario=usuario)
    _ejecutar(analisis, base, entrada)
    sesion.add(analisis)
    sesion.commit()
    return analisis


def obtener_analisis(sesion: Session, usuario: Usuario, analisis_id: int) -> Analisis:
    """Un aduanero solo ve los suyos; el admin ve todos. Lo ajeno se reporta como inexistente."""
    analisis = sesion.get(Analisis, analisis_id)
    if analisis is None or (usuario.rol != Rol.admin and analisis.usuario_id != usuario.id):
        raise AnalisisNoEncontrado(analisis_id)
    return analisis


@dataclass(frozen=True)
class FiltrosHistorial:
    desde: date | None = None
    hasta: date | None = None
    metodo: int | None = None
    estado: EstadoAnalisis | None = None
    # Solo lo usa el admin; un aduanero siempre ve únicamente los suyos.
    usuario_id: int | None = None


def consulta_visible(usuario: Usuario, usuario_id: int | None = None) -> Select:
    """Análisis que el usuario puede ver: los suyos, o todos (o los de usuario_id) si es admin."""
    consulta = select(Analisis)
    if usuario.rol != Rol.admin:
        return consulta.where(Analisis.usuario_id == usuario.id)
    if usuario_id is not None:
        consulta = consulta.where(Analisis.usuario_id == usuario_id)
    return consulta


def listar_analisis(
    sesion: Session, usuario: Usuario, filtros: FiltrosHistorial, pagina: int, tamano: int
) -> tuple[list[Analisis], int]:
    consulta = consulta_visible(usuario, filtros.usuario_id)
    # Las fechas se interpretan como días completos en UTC.
    if filtros.desde:
        consulta = consulta.where(Analisis.creado_en >= _inicio_del_dia(filtros.desde))
    if filtros.hasta:
        siguiente = _inicio_del_dia(filtros.hasta) + timedelta(days=1)
        consulta = consulta.where(Analisis.creado_en < siguiente)
    if filtros.metodo is not None:
        consulta = consulta.where(Analisis.metodo_sugerido == filtros.metodo)
    if filtros.estado is not None:
        consulta = consulta.where(Analisis.estado == filtros.estado)

    total = sesion.scalar(select(func.count()).select_from(consulta.subquery()))
    elementos = sesion.scalars(
        consulta.options(joinedload(Analisis.usuario))
        .order_by(Analisis.creado_en.desc(), Analisis.id.desc())
        .offset((pagina - 1) * tamano)
        .limit(tamano)
    ).all()
    return list(elementos), total


def _inicio_del_dia(dia: date) -> datetime:
    return datetime.combine(dia, time.min, tzinfo=UTC)


def responder_analisis(
    sesion: Session, base: BaseConocimiento, analisis: Analisis, respuestas: dict[str, Any]
) -> Analisis:
    if analisis.estado == EstadoAnalisis.completo:
        raise AnalisisCompleto(analisis.id)
    _validar_respuestas(base, respuestas)
    acumuladas = dict(analisis.entrada["respuestas"])
    for hecho, valor in respuestas.items():
        if valor is None:
            acumuladas.pop(hecho, None)
        else:
            acumuladas[hecho] = valor
    _ejecutar(analisis, base, {**analisis.entrada, "respuestas": acumuladas})
    sesion.commit()
    return analisis


def _validar_respuestas(base: BaseConocimiento, respuestas: dict[str, Any]) -> None:
    errores = [
        f"'{hecho}' es un dato de la factura, no una respuesta"
        for hecho in respuestas
        if hecho in base.hechos and base.hechos[hecho].fuente == "factura"
    ]
    if errores:
        raise HechosInvalidos(errores)


def _ejecutar(analisis: Analisis, base: BaseConocimiento, entrada: dict[str, Any]) -> None:
    # Si el motor rechaza la entrada, el análisis queda sin cambios.
    salida = analizar(base, entrada["factura"] | entrada["respuestas"])
    valor = salida["valor_aduana"]
    analisis.entrada = entrada
    analisis.resultado = salida
    analisis.estado = EstadoAnalisis(salida["estado"])
    analisis.metodo_sugerido = salida["metodo_sugerido"]
    analisis.valor_aduana_mxn = Decimal(valor["mxn"]) if valor and valor["mxn"] else None
    analisis.version_base = salida["version_base"]
