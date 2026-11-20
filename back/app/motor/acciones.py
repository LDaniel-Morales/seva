"""Ejecución de las acciones (`entonces`) de una regla sobre el estado del análisis.

`sumar` y `restar` registran cada concepto en incrementables o no_integrables y ajustan
valor_aduana_moneda_factura; por eso requieren que ese valor ya se haya calculado.
"""

from dataclasses import dataclass, field
from typing import Any

from app.motor import expresiones
from app.motor.base import (
    HECHO_DESCARTADOS,
    HECHO_INCREMENTABLES,
    HECHO_METODO,
    HECHO_NO_INTEGRABLES,
    HECHO_VALOR,
)


@dataclass(frozen=True)
class Nota:
    texto: str
    regla: str


@dataclass
class Estado:
    hechos: dict[str, Any]
    notas: list[Nota] = field(default_factory=list)
    # Método descartado → regla que lo descartó (para explicar el motivo en la salida).
    descartes: dict[int, str] = field(default_factory=dict)


def requisitos(accion: dict) -> set[str]:
    """Hechos que deben conocerse para ejecutar la acción. El motor nunca supone un monto."""
    tipo = accion["accion"]
    if tipo == "calcular":
        return expresiones.nombres(accion["expr"])
    if tipo in {"sumar", "restar"}:
        return {*accion["conceptos"], HECHO_VALOR}
    return set()


def ejecutar(accion: dict, estado: Estado, regla: str) -> None:
    tipo, hechos = accion["accion"], estado.hechos
    if tipo == "asignar":
        hechos[accion["hecho"]] = accion["valor"]
    elif tipo == "descartar_metodo":
        if accion["metodo"] not in hechos[HECHO_DESCARTADOS]:
            hechos[HECHO_DESCARTADOS].append(accion["metodo"])
            estado.descartes[accion["metodo"]] = regla
    elif tipo == "sugerir_metodo":
        hechos[HECHO_METODO] = accion["metodo"]
    elif tipo == "sumar":
        _ajustar(estado, accion["conceptos"], HECHO_INCREMENTABLES, regla, signo=1)
    elif tipo == "restar":
        _ajustar(estado, accion["conceptos"], HECHO_NO_INTEGRABLES, regla, signo=-1)
    elif tipo == "calcular":
        valores = {nombre: hechos[nombre] for nombre in expresiones.nombres(accion["expr"])}
        hechos[accion["hecho"]] = expresiones.evaluar(accion["expr"], valores)
    elif tipo == "nota":
        estado.notas.append(Nota(texto=accion["texto"], regla=regla))
    else:
        raise ValueError(f"acción '{tipo}' no soportada")


def _ajustar(estado: Estado, conceptos: list[str], destino: str, regla: str, signo: int):
    hechos = estado.hechos
    for concepto in conceptos:
        monto = hechos[concepto]
        # Un concepto en cero no ajusta el valor ni aparece en el desglose.
        if monto == 0:
            continue
        hechos[destino].append({"concepto": concepto, "monto": monto, "regla": regla})
        hechos[HECHO_VALOR] += signo * monto
