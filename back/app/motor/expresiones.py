"""Expresiones aritméticas de la acción `calcular` (p. ej. "precio_total + pagos_indirectos").

Solo se aceptan nombres de hechos, números, paréntesis y los operadores + - * /.
Se evalúan con Decimal; nunca se usa eval() de Python.
"""

import ast
import operator
from decimal import Decimal

_OPERADORES = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
}

_NODOS_PERMITIDOS = (
    ast.BinOp,
    ast.UnaryOp,
    ast.Name,
    ast.Constant,
    ast.operator,
    ast.USub,
    ast.Load,
)


class ExpresionInvalida(ValueError):
    pass


def analizar(expr: str) -> ast.expr:
    """Convierte el texto en un árbol y rechaza cualquier construcción no permitida."""
    try:
        arbol = ast.parse(expr, mode="eval").body
    except SyntaxError as error:
        raise ExpresionInvalida(f"sintaxis inválida en '{expr}'") from error
    for nodo in ast.walk(arbol):
        if not isinstance(nodo, _NODOS_PERMITIDOS):
            raise ExpresionInvalida(f"'{expr}' usa una construcción no permitida")
        if isinstance(nodo, ast.BinOp) and type(nodo.op) not in _OPERADORES:
            raise ExpresionInvalida(f"'{expr}' usa un operador no permitido")
        if isinstance(nodo, ast.UnaryOp) and not isinstance(nodo.op, ast.USub):
            raise ExpresionInvalida(f"'{expr}' usa un operador no permitido")
        if isinstance(nodo, ast.Constant) and (
            isinstance(nodo.value, bool) or not isinstance(nodo.value, int | float)
        ):
            raise ExpresionInvalida(f"'{expr}' tiene una constante no numérica")
    return arbol


def nombres(expr: str) -> set[str]:
    """Hechos que usa la expresión."""
    return {nodo.id for nodo in ast.walk(analizar(expr)) if isinstance(nodo, ast.Name)}


def evaluar(expr: str, valores: dict[str, Decimal]) -> Decimal:
    """Evalúa la expresión; `valores` debe traer todos los hechos que usa."""

    def _evaluar(nodo: ast.expr) -> Decimal:
        if isinstance(nodo, ast.Name):
            return Decimal(valores[nodo.id])
        if isinstance(nodo, ast.Constant):
            # str() evita arrastrar el error binario de un float literal.
            return Decimal(str(nodo.value))
        if isinstance(nodo, ast.UnaryOp):
            return -_evaluar(nodo.operand)
        assert isinstance(nodo, ast.BinOp)
        return _OPERADORES[type(nodo.op)](_evaluar(nodo.left), _evaluar(nodo.right))

    return _evaluar(analizar(expr))
