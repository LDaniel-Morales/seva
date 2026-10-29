"""Ejecuta el motor sobre cada caso de data/casos/ y compara contra su bloque `esperado`."""

import json
from decimal import Decimal

import pytest

from app.core.config import RAIZ_REPO
from app.motor import analizar

CASOS = sorted((RAIZ_REPO / "data" / "casos").glob("*.json"))


def test_hay_casos():
    assert CASOS


@pytest.mark.parametrize("ruta", CASOS, ids=[ruta.stem for ruta in CASOS])
def test_caso(base_real, ruta):
    caso = json.loads(ruta.read_text(encoding="utf-8"))
    entrada, esperado = caso["entrada"], caso["esperado"]

    salida = analizar(base_real, entrada["factura"] | entrada["respuestas"])

    for clave, valor in esperado.items():
        verificar(clave, valor, salida)


def verificar(clave, esperado, salida):
    disparadas = {paso["regla"] for paso in salida["traza"]}
    valor = salida["valor_aduana"] or {}
    if clave in {"estado", "metodo_sugerido"}:
        assert salida[clave] == esperado, clave
    elif clave == "metodos_descartados":
        assert [d["metodo"] for d in salida["metodos_descartados"]] == esperado
    elif clave == "valor_aduana_moneda_factura":
        assert Decimal(valor["moneda_factura"]) == Decimal(esperado)
    elif clave == "valor_aduana_mxn":
        assert Decimal(valor["mxn"]) == Decimal(esperado)
    elif clave == "conceptos_incrementables":
        assert [i["concepto"] for i in salida["incrementables"]] == esperado
    elif clave == "conceptos_no_integrables":
        assert [i["concepto"] for i in salida["no_integrables"]] == esperado
    elif clave == "notas_contienen":
        textos = " ".join(nota["texto"] for nota in salida["notas"])
        for fragmento in esperado:
            assert fragmento in textos, fragmento
    elif clave == "reglas_disparadas_incluyen":
        assert set(esperado) <= disparadas, set(esperado) - disparadas
    elif clave == "reglas_no_disparadas":
        assert not set(esperado) & disparadas, set(esperado) & disparadas
    elif clave == "preguntas_pendientes":
        assert [p["hecho"] for p in salida["preguntas_pendientes"]] == esperado
    else:
        pytest.fail(f"clave de 'esperado' no reconocida: {clave}")
