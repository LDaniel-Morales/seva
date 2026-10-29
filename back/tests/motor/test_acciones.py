from decimal import Decimal

import pytest

from app.motor.acciones import Estado, Nota, ejecutar, requisitos


@pytest.fixture
def estado() -> Estado:
    return Estado(
        hechos={
            "metodos_descartados": [],
            "incrementables": [],
            "no_integrables": [],
            "precio_total": Decimal("1000.00"),
            "pagos_indirectos": Decimal("50.00"),
            "flete_internacional": Decimal("120.50"),
            "seguro": Decimal("0"),
            "contribuciones_mx": Decimal("30.00"),
            "tipo_cambio": Decimal("18.2513"),
        }
    )


def test_asignar(estado):
    ejecutar({"accion": "asignar", "hecho": "vinculados", "valor": True}, estado, "R")

    assert estado.hechos["vinculados"] is True


def test_descartar_metodo_no_repite(estado):
    accion = {"accion": "descartar_metodo", "metodo": 1}

    ejecutar(accion, estado, "R1")
    ejecutar(accion, estado, "R2")

    assert estado.hechos["metodos_descartados"] == [1]
    assert estado.descartes == {1: "R1"}


def test_sugerir_metodo(estado):
    ejecutar({"accion": "sugerir_metodo", "metodo": 3}, estado, "R")

    assert estado.hechos["metodo_sugerido"] == 3


def test_calcular_con_decimal(estado):
    ejecutar(
        {
            "accion": "calcular",
            "hecho": "valor_aduana_moneda_factura",
            "expr": "precio_total + pagos_indirectos",
        },
        estado,
        "R",
    )

    assert estado.hechos["valor_aduana_moneda_factura"] == Decimal("1050.00")


def test_sumar_registra_conceptos_y_ajusta_el_valor(estado):
    estado.hechos["valor_aduana_moneda_factura"] = Decimal("1000.00")

    ejecutar({"accion": "sumar", "conceptos": ["flete_internacional", "seguro"]}, estado, "INC")

    assert estado.hechos["valor_aduana_moneda_factura"] == Decimal("1120.50")
    assert estado.hechos["incrementables"] == [
        {"concepto": "flete_internacional", "monto": Decimal("120.50"), "regla": "INC"}
    ]


def test_restar_registra_conceptos_y_ajusta_el_valor(estado):
    estado.hechos["valor_aduana_moneda_factura"] = Decimal("1000.00")

    ejecutar({"accion": "restar", "conceptos": ["contribuciones_mx"]}, estado, "NOI")

    assert estado.hechos["valor_aduana_moneda_factura"] == Decimal("970.00")
    assert estado.hechos["no_integrables"][0]["concepto"] == "contribuciones_mx"


def test_nota(estado):
    ejecutar({"accion": "nota", "texto": "Origen preferencial"}, estado, "NOT")

    assert estado.notas == [Nota(texto="Origen preferencial", regla="NOT")]


def test_requisitos_de_cada_accion():
    assert requisitos({"accion": "calcular", "expr": "a * b"}) == {"a", "b"}
    assert requisitos({"accion": "sumar", "conceptos": ["seguro"]}) == {
        "seguro",
        "valor_aduana_moneda_factura",
    }
    assert requisitos({"accion": "nota", "texto": "x"}) == set()
