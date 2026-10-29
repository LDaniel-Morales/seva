from decimal import Decimal

import pytest

from app.motor.expresiones import ExpresionInvalida, evaluar, nombres


def test_nombres():
    assert nombres("precio_total + pagos_indirectos + condicion_monto") == {
        "precio_total",
        "pagos_indirectos",
        "condicion_monto",
    }


def test_evalua_con_precision_decimal():
    resultado = evaluar("a * b", {"a": Decimal("4821.00"), "b": Decimal("21.3456")})

    assert resultado == Decimal("102907.1376")


def test_respeta_precedencia_parentesis_y_negativos():
    valores = {"a": Decimal("10"), "b": Decimal("4")}

    assert evaluar("a - b * 2", valores) == Decimal("2")
    assert evaluar("(a - b) * 2", valores) == Decimal("12")
    assert evaluar("-a + b", valores) == Decimal("-6")
    assert evaluar("a / b", valores) == Decimal("2.5")


def test_las_constantes_no_arrastran_error_binario():
    assert evaluar("a * 0.1", {"a": Decimal("3")}) == Decimal("0.3")


@pytest.mark.parametrize(
    "expr",
    ["__import__('os')", "a ** 2", "a if b else c", "a.real", "'texto'", "a +", "True + a"],
)
def test_rechaza_construcciones_no_permitidas(expr):
    with pytest.raises(ExpresionInvalida):
        nombres(expr)
