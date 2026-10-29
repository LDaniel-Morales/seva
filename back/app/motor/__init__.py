from typing import Any

from app.motor.base import BaseConocimiento, BaseConocimientoInvalida, cargar_base
from app.motor.hechos import HechosInvalidos
from app.motor.inferencia import inferir
from app.motor.salida import ESTADO_BORRADOR, ESTADO_COMPLETO, construir_salida


def analizar(base: BaseConocimiento, hechos: dict[str, Any]) -> dict[str, Any]:
    """Ejecuta el motor y devuelve su salida lista para JSON."""
    return construir_salida(base, inferir(base, hechos))


__all__ = [
    "ESTADO_BORRADOR",
    "ESTADO_COMPLETO",
    "BaseConocimiento",
    "BaseConocimientoInvalida",
    "HechosInvalidos",
    "analizar",
    "cargar_base",
]
