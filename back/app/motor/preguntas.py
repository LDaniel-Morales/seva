"""Preguntas pendientes: hechos que el usuario debe contestar para que el análisis avance.

Por cada regla que no se disparó y que todavía puede cumplirse (ninguna condición es falsa):
- si le falta una condición, se pregunta solo el primer hecho faltante en el orden del YAML,
  porque las siguientes condiciones suelen depender de esa respuesta;
- si sus condiciones se cumplen pero sus acciones requieren montos, se preguntan esos montos.

Los hechos derivados no se preguntan: los calcula el motor. Solo se devuelven las preguntas de
una capa a la vez (la de la regla de mayor prioridad con preguntas), para avanzar por pasos.
"""

from dataclasses import dataclass
from typing import Any

from app.motor.acciones import requisitos
from app.motor.base import Ayuda, BaseConocimiento, Regla
from app.motor.condiciones import evaluar_condicion


@dataclass(frozen=True)
class Pregunta:
    hecho: str
    texto: str
    tipo: str
    fuente: str
    capa: str
    dominio: tuple | None
    reglas: tuple[str, ...]
    fundamento: str
    ayuda: Ayuda | None = None


def preguntas_pendientes(
    base: BaseConocimiento, hechos: dict[str, Any], disparadas: set[str]
) -> list[Pregunta]:
    necesarias: dict[str, list[Regla]] = {}
    capa_actual: str | None = None
    for regla in base.reglas:
        if regla.id in disparadas:
            continue
        faltantes = _faltantes(base, regla, hechos)
        if not faltantes:
            continue
        capa_actual = capa_actual or regla.modulo
        if regla.modulo != capa_actual:
            continue
        for hecho in faltantes:
            necesarias.setdefault(hecho, []).append(regla)

    orden_catalogo = list(base.hechos)
    preguntas = []
    for id_ in sorted(necesarias, key=orden_catalogo.index):
        hecho, reglas = base.hechos[id_], necesarias[id_]
        preguntas.append(
            Pregunta(
                hecho=id_,
                texto=hecho.pregunta or id_,
                tipo=hecho.tipo,
                fuente=hecho.fuente,
                capa=capa_actual,
                dominio=hecho.dominio,
                reglas=tuple(regla.id for regla in reglas),
                fundamento=reglas[0].fundamento,
                ayuda=hecho.ayuda,
            )
        )
    return preguntas


def _faltantes(base: BaseConocimiento, regla: Regla, hechos: dict[str, Any]) -> list[str]:
    resultados = [evaluar_condicion(condicion, hechos) for condicion in regla.si]
    if False in resultados:
        return []
    for condicion, resultado in zip(regla.si, resultados, strict=True):
        if resultado is None:
            return [condicion.hecho] if _preguntable(base, condicion.hecho) else []
    return sorted(
        nombre
        for accion in regla.entonces
        for nombre in requisitos(accion)
        if nombre not in hechos and _preguntable(base, nombre)
    )


def _preguntable(base: BaseConocimiento, id_hecho: str) -> bool:
    return base.hechos[id_hecho].fuente != "derivado"
