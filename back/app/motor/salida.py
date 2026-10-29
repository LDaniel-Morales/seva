"""Salida del motor lista para JSON: es lo que se guarda en el análisis y lo que ve la interfaz.

Los montos se entregan como texto exacto (sin redondear); la interfaz decide cómo mostrarlos.
El valor en aduana solo se informa cuando el análisis está completo: en un borrador sería parcial.
"""

from dataclasses import asdict
from datetime import date
from decimal import Decimal
from typing import Any

from app.motor.base import (
    HECHO_INCREMENTABLES,
    HECHO_METODO,
    HECHO_NO_INTEGRABLES,
    HECHO_VALOR,
    BaseConocimiento,
)
from app.motor.inferencia import ResultadoInferencia

ESTADO_BORRADOR = "borrador"
ESTADO_COMPLETO = "completo"


def construir_salida(base: BaseConocimiento, resultado: ResultadoInferencia) -> dict[str, Any]:
    reglas = {regla.id: regla for regla in base.reglas}
    hechos = resultado.hechos

    def ajustes(destino: str) -> list[dict[str, Any]]:
        return [
            {
                "concepto": ajuste["concepto"],
                "descripcion": base.hechos[ajuste["concepto"]].pregunta,
                "monto": ajuste["monto"],
                "regla": ajuste["regla"],
                "fundamento": reglas[ajuste["regla"]].fundamento,
            }
            for ajuste in hechos[destino]
        ]

    salida = {
        "estado": ESTADO_COMPLETO if resultado.completo else ESTADO_BORRADOR,
        "metodo_sugerido": hechos.get(HECHO_METODO),
        "metodos_descartados": [
            {
                "metodo": metodo,
                "regla": regla,
                "motivo": reglas[regla].explicacion,
                "fundamento": reglas[regla].fundamento,
            }
            for metodo, regla in resultado.descartes.items()
        ],
        "valor_aduana": _valor_aduana(resultado),
        "incrementables": ajustes(HECHO_INCREMENTABLES),
        "no_integrables": ajustes(HECHO_NO_INTEGRABLES),
        "notas": [
            {"texto": nota.texto, "regla": nota.regla, "fundamento": reglas[nota.regla].fundamento}
            for nota in resultado.notas
        ],
        "traza": [asdict(paso) for paso in resultado.traza],
        "preguntas_pendientes": [asdict(pregunta) for pregunta in resultado.preguntas],
        "version_base": resultado.version_base,
    }
    return _a_json(salida)


def _valor_aduana(resultado: ResultadoInferencia) -> dict[str, Any] | None:
    hechos = resultado.hechos
    if not resultado.completo or HECHO_VALOR not in hechos:
        return None
    return {
        "moneda": hechos.get("moneda"),
        "moneda_factura": hechos[HECHO_VALOR],
        "tipo_cambio": hechos.get("tipo_cambio"),
        "mxn": hechos.get("valor_aduana_mxn"),
    }


def _a_json(valor: Any) -> Any:
    if isinstance(valor, Decimal):
        return str(valor)
    if isinstance(valor, date):
        return valor.isoformat()
    if isinstance(valor, dict):
        return {clave: _a_json(elemento) for clave, elemento in valor.items()}
    if isinstance(valor, list | tuple):
        return [_a_json(elemento) for elemento in valor]
    return valor
