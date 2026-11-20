"""Normalización de los hechos de entrada (factura y respuestas) según el catálogo.

Los montos se convierten a Decimal. Un float se rechaza porque ya perdió precisión;
los montos deben llegar como texto ("4821.00"), entero o Decimal.
"""

from datetime import date
from decimal import Decimal, InvalidOperation
from typing import Any

from app.motor.base import BaseConocimiento, Hecho


class HechosInvalidos(ValueError):
    def __init__(self, errores: list[str]):
        self.errores = errores
        super().__init__("; ".join(errores))


def normalizar_hechos(base: BaseConocimiento, entrada: dict[str, Any]) -> dict[str, Any]:
    """Valida cada hecho de entrada contra el catálogo y lo convierte a su tipo.

    Un valor None se interpreta como "sin respuesta" y el hecho queda desconocido.
    """
    hechos: dict[str, Any] = {}
    errores: list[str] = []
    for id_, valor in entrada.items():
        hecho = base.hechos.get(id_)
        if hecho is None:
            errores.append(f"'{id_}' no está en el catálogo de hechos")
            continue
        if hecho.fuente == "derivado":
            errores.append(f"'{id_}' es un hecho derivado; lo calcula el motor")
            continue
        if valor is None:
            continue
        try:
            hechos[id_] = _convertir(hecho, valor)
        except ValueError as error:
            errores.append(f"'{id_}': {error}")
    if errores:
        raise HechosInvalidos(errores)
    return hechos


def a_decimal(valor: Any) -> Decimal:
    if isinstance(valor, bool):
        raise ValueError("se esperaba un número")
    if isinstance(valor, float):
        raise ValueError("los montos deben escribirse como texto, entero o Decimal, no float")
    try:
        numero = Decimal(valor) if isinstance(valor, int | Decimal) else Decimal(str(valor).strip())
    except InvalidOperation as error:
        raise ValueError(f"'{valor}' no es un número") from error
    if not numero.is_finite():
        raise ValueError(f"'{valor}' no es un número finito")
    return numero


def _convertir(hecho: Hecho, valor: Any) -> Any:
    if hecho.tipo == "bool":
        if not isinstance(valor, bool):
            raise ValueError("se esperaba verdadero o falso")
        return valor
    if hecho.tipo == "decimal":
        return a_decimal(valor)
    if hecho.tipo == "enum":
        if valor not in hecho.dominio:
            raise ValueError(f"'{valor}' no es una opción válida {list(hecho.dominio)}")
        return valor
    if hecho.tipo == "fecha":
        if isinstance(valor, date):
            return valor
        try:
            return date.fromisoformat(str(valor))
        except ValueError as error:
            raise ValueError(f"'{valor}' no es una fecha AAAA-MM-DD") from error
    if hecho.tipo == "lista":
        if not isinstance(valor, list):
            raise ValueError("se esperaba una lista")
        if hecho.dominio:
            fuera = [elemento for elemento in valor if elemento not in hecho.dominio]
            if fuera:
                raise ValueError(f"{fuera} no son opciones válidas {list(hecho.dominio)}")
        return list(valor)
    raise ValueError(f"tipo '{hecho.tipo}' no soportado")
