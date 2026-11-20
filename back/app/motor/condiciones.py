"""Evaluación de las condiciones (`si`) de una regla.

Una condición sobre un hecho desconocido no es verdadera ni falsa: queda pendiente (None)
y el hecho se reporta como faltante, para que el motor pueda preguntarlo.
"""

from dataclasses import dataclass, field
from decimal import Decimal
from typing import Any

from app.motor.base import Condicion


@dataclass(frozen=True)
class Evaluacion:
    cumple: bool | None
    faltantes: frozenset[str] = field(default_factory=frozenset)


def evaluar_condicion(condicion: Condicion, hechos: dict[str, Any]) -> bool | None:
    op, conocido = condicion.op, condicion.hecho in hechos
    if op == "conocido":
        return conocido
    if op == "desconocido":
        return not conocido
    if not conocido:
        return None

    actual, esperado = hechos[condicion.hecho], condicion.valor
    if op == "eq":
        return _iguales(actual, esperado)
    if op == "ne":
        return not _iguales(actual, esperado)
    if op == "in":
        return any(_iguales(actual, opcion) for opcion in esperado)
    if op == "gt":
        return Decimal(actual) > Decimal(str(esperado))
    if op == "vacio":
        return len(actual) == 0
    if op == "no_vacio":
        return len(actual) > 0
    if op == "contiene":
        return any(_iguales(elemento, esperado) for elemento in actual)
    if op == "no_contiene":
        return not any(_iguales(elemento, esperado) for elemento in actual)
    raise ValueError(f"operador '{op}' no soportado")


def evaluar_condiciones(condiciones: tuple[Condicion, ...], hechos: dict[str, Any]) -> Evaluacion:
    """Todas deben cumplirse. Una sola falsa basta para descartar la regla."""
    faltantes: set[str] = set()
    for condicion in condiciones:
        resultado = evaluar_condicion(condicion, hechos)
        if resultado is False:
            return Evaluacion(cumple=False)
        if resultado is None:
            faltantes.add(condicion.hecho)
    if faltantes:
        return Evaluacion(cumple=None, faltantes=frozenset(faltantes))
    return Evaluacion(cumple=True)


def _iguales(actual: Any, esperado: Any) -> bool:
    # En Python True == 1; aquí un booleano solo es igual a otro booleano.
    if isinstance(actual, bool) or isinstance(esperado, bool):
        return type(actual) is type(esperado) and actual == esperado
    if isinstance(actual, Decimal) and isinstance(esperado, int | float | str):
        return actual == Decimal(str(esperado))
    return actual == esperado
