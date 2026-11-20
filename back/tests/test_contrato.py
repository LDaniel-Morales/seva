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

    assert entrada.version_contrato == "1.1"
    assert entrada.operacion is None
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


OPERACION = {
    "rfc_importador": " ime140822kq7 ",
    "fraccion_arancelaria": "8467.19.99",
    "descripcion_mercancia": "Equipo neumático",
    "fecha_entrada": "2026-10-13",
}


def test_acepta_la_operacion_y_normaliza_rfc_y_textos():
    entrada = AnalisisCrear(factura=FACTURA, operacion=OPERACION)

    assert entrada.operacion.rfc_importador == "IME140822KQ7"
    assert entrada.operacion.fraccion_arancelaria == "8467.19.99"
    assert entrada.model_dump(mode="json")["operacion"]["fecha_entrada"] == "2026-10-13"


@pytest.mark.parametrize("fraccion", ["8467.19.99", "8467.19.99 01", "8467.19.9901"])
def test_acepta_la_fraccion_con_o_sin_nico(fraccion):
    entrada = AnalisisCrear(
        factura=FACTURA, operacion=OPERACION | {"fraccion_arancelaria": fraccion}
    )

    assert entrada.operacion.fraccion_arancelaria == fraccion


@pytest.mark.parametrize(
    ("cambio", "campo"),
    [
        ({"rfc_importador": "IME14082"}, "rfc_importador"),
        ({"rfc_importador": "1ME140822KQ7"}, "rfc_importador"),
        ({"fraccion_arancelaria": "84671999"}, "fraccion_arancelaria"),
        ({"descripcion_mercancia": "   "}, "descripcion_mercancia"),
        ({"pais": "IT"}, "pais"),
    ],
)
def test_rechaza_operaciones_invalidas(cambio, campo):
    with pytest.raises(ValidationError, match=campo):
        AnalisisCrear(factura=FACTURA, operacion=OPERACION | cambio)


def test_sigue_aceptando_el_contrato_1_0_sin_operacion():
    entrada = AnalisisCrear(version_contrato="1.0", factura=FACTURA)

    assert entrada.version_contrato == "1.0"
    assert entrada.operacion is None


def test_rechaza_versiones_desconocidas():
    with pytest.raises(ValidationError, match="version_contrato"):
        AnalisisCrear(version_contrato="2.0", factura=FACTURA)
