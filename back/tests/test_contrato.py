from decimal import Decimal

import pytest
from pydantic import ValidationError

from app.schemas.analisis import INCOTERMS, MONEDAS, AnalisisCrear, Factura

FACTURA = {
    "precio_total": "4821.00",
    "moneda": "EUR",
    "incoterm": "EXW",
    "embalaje_en_factura": "100.00",
    "origen_preferencial_declarado": True,
    "partidas": [{"descripcion": "Embalaje", "importe": "100.00"}],
}


def test_los_dominios_coinciden_con_el_catalogo(base_real):
    assert base_real.hechos["moneda"].dominio == MONEDAS
    assert base_real.hechos["incoterm"].dominio == INCOTERMS


def test_los_campos_de_la_factura_son_los_hechos_de_fuente_factura(base_real):
    de_factura = {h.id for h in base_real.hechos.values() if h.fuente == "factura"}

    assert set(Factura.model_fields) == de_factura


def test_acepta_una_factura_valida_y_conserva_montos_exactos():
    entrada = AnalisisCrear(factura=FACTURA)

    assert entrada.version_contrato == "1.0"
    assert entrada.factura.precio_total == Decimal("4821.00")
    assert entrada.model_dump(mode="json")["factura"]["precio_total"] == "4821.00"


@pytest.mark.parametrize(
    ("cambio", "mensaje"),
    [
        ({"precio_total": 4821.5}, "como texto"),
        ({"precio_total": "0"}, "greater than 0"),
        ({"moneda": "JPY"}, "moneda"),
        ({"incoterm": "FOX"}, "incoterm"),
        ({"embalaje_en_factura": "-1"}, "greater than or equal"),
        ({"descuento": "10"}, "descuento"),
    ],
)
def test_rechaza_facturas_invalidas(cambio, mensaje):
    with pytest.raises(ValidationError, match=mensaje):
        Factura(**(FACTURA | cambio))


def test_rechaza_otra_version_del_contrato():
    with pytest.raises(ValidationError, match="version_contrato"):
        AnalisisCrear(version_contrato="2.0", factura=FACTURA)
