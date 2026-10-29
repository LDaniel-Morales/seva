from datetime import date
from decimal import Decimal

import pytest

from app.motor.hechos import HechosInvalidos, normalizar_hechos


def test_convierte_cada_hecho_a_su_tipo(base_real):
    hechos = normalizar_hechos(
        base_real,
        {
            "precio_total": "4821.00",
            "embalaje_en_factura": 100,
            "moneda": "EUR",
            "fecha_factura": "2026-10-01",
            "hay_compraventa": True,
            "vinculacion_supuestos": [2, 5],
            "partidas": [{"descripcion": "Compresor"}],
        },
    )

    assert hechos["precio_total"] == Decimal("4821.00")
    assert isinstance(hechos["embalaje_en_factura"], Decimal)
    assert hechos["fecha_factura"] == date(2026, 10, 1)
    assert hechos["vinculacion_supuestos"] == [2, 5]


def test_un_valor_none_deja_el_hecho_desconocido(base_real):
    assert normalizar_hechos(base_real, {"seguro": None}) == {}


@pytest.mark.parametrize(
    ("hecho", "valor", "mensaje"),
    [
        ("precio_total", 4821.0, "no float"),
        ("precio_total", "cuatro mil", "no es un número"),
        ("precio_total", "NaN", "no es un número finito"),
        ("hay_compraventa", "si", "verdadero o falso"),
        ("incoterm", "FOX", "no es una opción válida"),
        ("fecha_factura", "01/10/2026", "AAAA-MM-DD"),
        ("vinculacion_supuestos", [9], "no son opciones válidas"),
        ("partidas", "una", "se esperaba una lista"),
    ],
)
def test_rechaza_valores_invalidos(base_real, hecho, valor, mensaje):
    with pytest.raises(HechosInvalidos, match=mensaje):
        normalizar_hechos(base_real, {hecho: valor})


def test_rechaza_hechos_fuera_del_catalogo_y_derivados(base_real):
    with pytest.raises(HechosInvalidos) as error:
        normalizar_hechos(base_real, {"precio": "1", "metodo_sugerido": 1})

    assert len(error.value.errores) == 2
