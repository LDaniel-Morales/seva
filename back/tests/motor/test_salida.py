import json

from app.motor import analizar
from tests.motor.test_preguntas import CAPA_1_FAVORABLE, CAPA_2_EXW, FACTURA


def test_metodo_1_completo(base_real):
    salida = analizar(base_real, FACTURA | CAPA_1_FAVORABLE | CAPA_2_EXW)

    assert salida["estado"] == "completo"
    assert salida["metodo_sugerido"] == 1
    assert salida["metodos_descartados"] == []
    assert salida["valor_aduana"] == {
        "moneda": "EUR",
        "moneda_factura": "6071.00",
        "tipo_cambio": "21.0000",
        "mxn": "127491.000000",
    }
    assert salida["preguntas_pendientes"] == []
    assert salida["version_base"] == "0.1.3"


def test_desglose_de_incrementables_con_fundamento(base_real):
    salida = analizar(base_real, FACTURA | CAPA_1_FAVORABLE | CAPA_2_EXW)

    flete = next(i for i in salida["incrementables"] if i["concepto"] == "flete_internacional")
    assert flete["monto"] == "950.00"
    assert flete["regla"] == "C2-INC-05"
    assert flete["fundamento"].startswith("Arts. 56 fr. I y 65")
    assert flete["descripcion"] == "Flete internacional hasta territorio nacional"
    assert salida["no_integrables"] == []


def test_notas_y_traza(base_real):
    salida = analizar(base_real, FACTURA | CAPA_1_FAVORABLE | CAPA_2_EXW)

    reglas_de_notas = [nota["regla"] for nota in salida["notas"]]
    assert reglas_de_notas == ["C2-INC-04", "C2-NOT-01"]
    assert salida["traza"][0] == {
        "orden": 1,
        "regla": "C1-F1-00",
        "modulo": "C1",
        "nombre": "Sin restricciones",
        "explicacion": "El vendedor no impone restricciones al uso o la reventa de la mercancía.",
        "fundamento": "Art. 67 fr. I LA; Art. 1.1 a) Acuerdo OMC",
    }


def test_explica_por_que_se_descarto_cada_metodo(base_real):
    respuestas = {
        "hay_compraventa": False,
        "hay_identicas_aceptadas": False,
        "hay_similares_aceptadas": True,
    }

    salida = analizar(base_real, FACTURA | respuestas)

    assert salida["metodo_sugerido"] == 3
    assert [d["metodo"] for d in salida["metodos_descartados"]] == [1, 2]
    assert salida["metodos_descartados"][0]["regla"] == "C1-F0-01"
    assert "compraventa" in salida["metodos_descartados"][0]["motivo"]
    assert salida["valor_aduana"] is None


def test_un_borrador_no_informa_valor_y_lista_las_preguntas(base_real):
    salida = analizar(base_real, FACTURA | CAPA_1_FAVORABLE)

    assert salida["estado"] == "borrador"
    assert salida["metodo_sugerido"] == 1
    assert salida["valor_aduana"] is None
    pregunta = salida["preguntas_pendientes"][0]
    assert set(pregunta) == {
        "hecho",
        "texto",
        "tipo",
        "fuente",
        "capa",
        "dominio",
        "reglas",
        "fundamento",
        "ayuda",
    }
    assert set(pregunta["ayuda"]) == {"simple", "ejemplo", "articulo"}
    assert pregunta["ayuda"]["articulo"].startswith("Art.")


def test_la_salida_se_puede_guardar_como_json(base_real):
    salida = analizar(base_real, FACTURA | {"vinculacion_supuestos": [2]})

    assert json.loads(json.dumps(salida)) == salida
