from decimal import Decimal

import pytest

from app.motor.base import Condicion
from app.motor.condiciones import evaluar_condicion, evaluar_condiciones

HECHOS = {
    "hay_compraventa": True,
    "incoterm": "EXW",
    "comisiones_venta": Decimal("150.00"),
    "seguro": Decimal("0"),
    "vinculacion_supuestos": [],
    "metodos_descartados": [1, 2],
}


@pytest.mark.parametrize(
    ("hecho", "op", "valor", "esperado"),
    [
        ("hay_compraventa", "eq", True, True),
        ("hay_compraventa", "eq", False, False),
        ("incoterm", "ne", "CIF", True),
        ("incoterm", "ne", "EXW", False),
        ("incoterm", "in", ["FCA", "EXW"], True),
        ("incoterm", "in", ["CIF", "CIP"], False),
        ("comisiones_venta", "gt", 0, True),
        ("comisiones_venta", "gt", 150, False),
        ("seguro", "gt", 0, False),
        ("comisiones_venta", "eq", "150", True),
        ("vinculacion_supuestos", "vacio", None, True),
        ("metodos_descartados", "vacio", None, False),
        ("vinculacion_supuestos", "no_vacio", None, False),
        ("metodos_descartados", "no_vacio", None, True),
        ("metodos_descartados", "contiene", 2, True),
        ("metodos_descartados", "contiene", 3, False),
        ("metodos_descartados", "no_contiene", 3, True),
        ("metodos_descartados", "no_contiene", 1, False),
        ("incoterm", "conocido", None, True),
        ("tipo_cambio", "conocido", None, False),
        ("tipo_cambio", "desconocido", None, True),
        ("incoterm", "desconocido", None, False),
    ],
)
def test_operadores(hecho, op, valor, esperado):
    assert evaluar_condicion(Condicion(hecho, op, valor), HECHOS) is esperado


@pytest.mark.parametrize("op", ["eq", "ne", "in", "gt", "vacio", "no_vacio", "contiene"])
def test_hecho_desconocido_queda_pendiente(op):
    assert evaluar_condicion(Condicion("tipo_cambio", op, 1), HECHOS) is None


def test_un_booleano_no_es_igual_a_un_entero():
    hechos = {"metodos_descartados": [1], "hay_compraventa": True}

    assert evaluar_condicion(Condicion("metodos_descartados", "contiene", True), hechos) is False
    assert evaluar_condicion(Condicion("hay_compraventa", "eq", 1), hechos) is False


def test_todas_las_condiciones_se_cumplen():
    condiciones = (
        Condicion("hay_compraventa", "eq", True),
        Condicion("incoterm", "eq", "EXW"),
    )

    assert evaluar_condiciones(condiciones, HECHOS).cumple is True


def test_una_condicion_falsa_descarta_aunque_falten_hechos():
    condiciones = (
        Condicion("tipo_cambio", "gt", 0),
        Condicion("incoterm", "eq", "CIF"),
    )

    evaluacion = evaluar_condiciones(condiciones, HECHOS)

    assert evaluacion.cumple is False
    assert evaluacion.faltantes == frozenset()


def test_reporta_los_hechos_faltantes():
    condiciones = (
        Condicion("hay_compraventa", "eq", True),
        Condicion("restriccion_existe", "eq", False),
        Condicion("tipo_cambio", "gt", 0),
    )

    evaluacion = evaluar_condiciones(condiciones, HECHOS)

    assert evaluacion.cumple is None
    assert evaluacion.faltantes == {"restriccion_existe", "tipo_cambio"}
