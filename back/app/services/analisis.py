"""Análisis de valoración: crear, contestar preguntas pendientes y consultar.

La entrada (factura y respuestas) se guarda tal como llegó y el motor se vuelve a ejecutar
completo con cada respuesta. Un análisis completo es inmutable: si cambian los datos se crea
uno nuevo, para saber qué versión de las reglas produjo cada resultado.
"""

from decimal import Decimal
from typing import Any

from sqlalchemy.orm import Session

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
