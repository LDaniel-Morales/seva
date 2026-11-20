from decimal import Decimal

import pytest

from app.motor.base import construir_base
from app.motor.hechos import HechosInvalidos
from app.motor.inferencia import inferir


def regla(id_, prioridad, si, entonces, modulo="C1"):
    return {
        "id": id_,
        "modulo": modulo,
        "nombre": f"Regla {id_}",
        "prioridad": prioridad,
        "si": si,
        "entonces": entonces,
        "fundamento": f"Fundamento {id_}",
        "explicacion": f"Explicación {id_}",
    }


def disparadas(resultado) -> list[str]:
    return [paso.regla for paso in resultado.traza]


# --- Mecánica del encadenamiento (bases pequeñas) ---


def test_dispara_por_prioridad_descendente(base_minima):
    nota = [{"accion": "nota", "texto": "x"}]
    si = [{"hecho": "hay_compraventa", "op": "eq", "valor": True}]
    base_minima["reglas"] = [regla("BAJA", 10, si, nota), regla("ALTA", 90, si, nota)]

    resultado = inferir(construir_base(base_minima), {"hay_compraventa": True})

    assert disparadas(resultado) == ["ALTA", "BAJA"]


def test_cada_regla_se_dispara_una_sola_vez(base_minima):
    base_minima["reglas"] = [
        regla(
            "NOTA",
            50,
            [{"hecho": "hay_compraventa", "op": "eq", "valor": True}],
            [{"accion": "nota", "texto": "Solo una vez"}],
        )
    ]

    resultado = inferir(construir_base(base_minima), {"hay_compraventa": True})

    assert disparadas(resultado) == ["NOTA"]
    assert len(resultado.notas) == 1


def test_un_hecho_derivado_habilita_una_regla_de_mayor_prioridad(base_minima):
    base_minima["reglas"] = [
        regla(
            "DERIVA",
            10,
            [{"hecho": "hay_compraventa", "op": "eq", "valor": True}],
            [{"accion": "asignar", "hecho": "metodo_1_aplica", "valor": True}],
        ),
        regla(
            "INTERMEDIA",
            50,
            [{"hecho": "hay_compraventa", "op": "eq", "valor": True}],
            [{"accion": "nota", "texto": "x"}],
        ),
        regla(
            "USA",
            90,
            [{"hecho": "metodo_1_aplica", "op": "eq", "valor": True}],
            [{"accion": "sugerir_metodo", "metodo": 1}],
        ),
    ]

    resultado = inferir(construir_base(base_minima), {"hay_compraventa": True})

    assert disparadas(resultado) == ["INTERMEDIA", "DERIVA", "USA"]
    assert resultado.hechos["metodo_sugerido"] == 1


def test_se_detiene_cuando_ninguna_regla_esta_habilitada(base_minima):
    resultado = inferir(construir_base(base_minima), {"hay_compraventa": True})

    assert resultado.traza == []
    assert resultado.hechos["metodos_descartados"] == []


def test_las_acciones_esperan_a_que_se_conozcan_sus_hechos(base_minima):
    base_minima["reglas"].append(
        regla(
            "SUMA",
            25,
            [{"hecho": "metodo_1_aplica", "op": "eq", "valor": True}],
            [{"accion": "sumar", "conceptos": ["flete"]}],
            modulo="C2",
        )
    )
    base_minima["reglas"].append(
        regla(
            "APLICA",
            70,
            [{"hecho": "hay_compraventa", "op": "eq", "valor": True}],
            [{"accion": "asignar", "hecho": "metodo_1_aplica", "valor": True}],
        )
    )
    base = construir_base(base_minima)

    sin_precio = inferir(base, {"hay_compraventa": True, "flete": "10"})
    completo = inferir(base, {"hay_compraventa": True, "flete": "10", "precio_total": "100"})

    assert disparadas(sin_precio) == ["APLICA"]
    assert disparadas(completo) == ["APLICA", "R-2", "SUMA"]
    assert completo.hechos["valor_aduana_moneda_factura"] == Decimal("110")


def test_la_traza_conserva_explicacion_y_fundamento(base_minima):
    resultado = inferir(construir_base(base_minima), {"hay_compraventa": False})

    paso = resultado.traza[0]
    assert (paso.orden, paso.regla, paso.modulo) == (1, "R-1", "C1")
    assert paso.explicacion == "No hay compraventa."
    assert paso.fundamento == "Art. 64 LA"
    assert resultado.version_base == "9.9.9"


def test_rechaza_hechos_de_entrada_invalidos(base_minima):
    with pytest.raises(HechosInvalidos):
        inferir(construir_base(base_minima), {"precio_total": 100.5})


# --- Recorridos sobre la base real ---

CASCADA_SIN_METODOS = {
    "hay_compraventa": False,
    "hay_identicas_aceptadas": False,
    "hay_similares_aceptadas": False,
    "invertir_4_5": False,
    "hay_reventa_mx_90d": False,
    "costos_productor_disponibles": False,
}


def test_metodo_1_con_exw_suma_transporte_y_convierte_a_pesos(base_real):
    resultado = inferir(
        base_real,
        {
            "precio_total": "4821.00",
            "moneda": "EUR",
            "incoterm": "EXW",
            "embalaje_en_factura": "100.00",
            "origen_preferencial_declarado": True,
            "hay_compraventa": True,
            "restriccion_existe": False,
            "condicion_existe": False,
            "reversion_existe": False,
            "vinculacion_supuestos": [],
            "pagos_indirectos": "0",
            "carga_origen": "50.00",
            "flete_origen": "200.00",
            "flete_internacional": "800.00",
            "seguro": "30.00",
            "gastos_conexos": "40.00",
            "tipo_cambio": "21.5000",
        },
    )

    assert disparadas(resultado) == [
        "C1-F1-00",
        "C1-F2-00",
        "C1-F3-00",
        "C1-F4-02",
        "C1-F5-00",
        "C1-FIN-01",
        "C2-PRE-01",
        "C2-INC-04",
        "C2-INC-05",
        "C2-TC-01",
        "C2-NOT-01",
    ]
    assert resultado.hechos["metodo_sugerido"] == 1
    assert resultado.hechos["valor_aduana_moneda_factura"] == Decimal("5941.00")
    assert resultado.hechos["valor_aduana_mxn"] == Decimal("127731.5")
    conceptos = [i["concepto"] for i in resultado.hechos["incrementables"]]
    assert "embalaje_en_factura" not in conceptos


def test_cascada_completa_llega_al_ultimo_recurso(base_real):
    resultado = inferir(base_real, CASCADA_SIN_METODOS)

    assert resultado.hechos["metodos_descartados"] == [1, 2, 3, 4, 5]
    assert resultado.hechos["metodo_sugerido"] == 6
    assert disparadas(resultado)[-1] == "CM-M6-01"


def test_cascada_invertida_prueba_el_reconstruido_antes_que_el_deductivo(base_real):
    entrada = CASCADA_SIN_METODOS | {"invertir_4_5": True, "hay_reventa_mx_90d": True}

    resultado = inferir(base_real, entrada)

    assert resultado.hechos["metodos_descartados"] == [1, 2, 3, 5]
    assert resultado.hechos["metodo_sugerido"] == 4
    assert "CM-M4-02" in disparadas(resultado)
