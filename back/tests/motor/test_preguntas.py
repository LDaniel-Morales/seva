from app.motor.inferencia import inferir

FACTURA = {
    "precio_total": "4821.00",
    "moneda": "EUR",
    "incoterm": "EXW",
    "embalaje_en_factura": "100.00",
    "origen_preferencial_declarado": True,
}

CAPA_1_FAVORABLE = {
    "hay_compraventa": True,
    "restriccion_existe": False,
    "condicion_existe": False,
    "reversion_existe": False,
    "vinculacion_supuestos": [],
}

CAPA_2_EXW = {
    "pagos_indirectos": "0",
    "comisiones_venta": "0",
    "comisiones_compra": "0",
    "envases_no_incluidos": "0",
    "embalaje_no_incluido": "0",
    "carga_origen": "35.00",
    "flete_origen": "180.00",
    "flete_internacional": "950.00",
    "seguro": "25.00",
    "gastos_conexos": "60.00",
    "assists": "0",
    "regalias": "0",
    "no_integrables_post_importacion": "0",
    "flete_seguro_en_mexico": "0",
    "contribuciones_mx": "0",
    "intereses_desglosados": "0",
    "tipo_cambio": "21.0000",
}


def hechos(resultado) -> list[str]:
    return [pregunta.hecho for pregunta in resultado.preguntas]


def test_sin_respuestas_pregunta_los_cinco_filtros_de_la_capa_1(base_real):
    resultado = inferir(base_real, FACTURA)

    assert hechos(resultado) == [
        "hay_compraventa",
        "restriccion_existe",
        "condicion_existe",
        "reversion_existe",
        "vinculacion_supuestos",
    ]
    assert {pregunta.capa for pregunta in resultado.preguntas} == {"C1"}
    assert not resultado.completo


def test_la_pregunta_trae_su_texto_tipo_y_fundamento(base_real):
    [pregunta, *_] = inferir(base_real, FACTURA).preguntas

    assert pregunta.texto.startswith("¿La mercancía fue comprada")
    assert pregunta.tipo == "bool"
    assert pregunta.fundamento == "Art. 64 LA; Art. 1.1 Acuerdo OMC"
    assert "C1-F0-01" in pregunta.reglas


def test_solo_pregunta_el_detalle_de_lo_que_existe(base_real):
    respuestas = CAPA_1_FAVORABLE | {
        "restriccion_existe": True,
        "vinculacion_supuestos": [5],
    }

    resultado = inferir(base_real, FACTURA | respuestas)

    assert hechos(resultado) == ["restriccion_tipo", "vinculacion_influyo"]
    assert "metodo_sugerido" not in resultado.hechos


def test_no_concluye_metodo_1_mientras_falte_el_detalle_de_un_filtro(base_real):
    respuestas = CAPA_1_FAVORABLE | {"condicion_existe": True}

    resultado = inferir(base_real, FACTURA | respuestas)

    assert hechos(resultado) == ["condicion_cuantificable"]
    assert "metodo_sugerido" not in resultado.hechos


def test_al_superar_la_capa_1_pasa_a_la_capa_2(base_real):
    resultado = inferir(base_real, FACTURA | CAPA_1_FAVORABLE)

    assert resultado.hechos["metodo_sugerido"] == 1
    assert {pregunta.capa for pregunta in resultado.preguntas} == {"C2"}
    pendientes = hechos(resultado)
    assert {"pagos_indirectos", "flete_internacional", "tipo_cambio"} <= set(pendientes)
    # Sin condición ni reversión no se preguntan sus montos.
    assert not {"condicion_monto", "reversion_cuantificable", "reversion_monto"} & set(pendientes)


def test_con_todo_contestado_el_analisis_queda_completo(base_real):
    resultado = inferir(base_real, FACTURA | CAPA_1_FAVORABLE | CAPA_2_EXW)

    assert resultado.completo
    assert resultado.preguntas == []


def test_al_descartar_el_metodo_1_ya_no_pregunta_los_demas_filtros(base_real):
    resultado = inferir(base_real, FACTURA | {"hay_compraventa": False})

    assert hechos(resultado) == ["hay_identicas_aceptadas"]
    assert resultado.preguntas[0].capa == "CM"


def test_la_cascada_avanza_metodo_por_metodo(base_real):
    sin_identicas = {
        "hay_compraventa": False,
        "hay_identicas_aceptadas": False,
        "hay_similares_aceptadas": False,
    }

    resultado = inferir(base_real, FACTURA | sin_identicas)

    assert hechos(resultado) == [
        "invertir_4_5",
        "hay_reventa_mx_90d",
        "costos_productor_disponibles",
    ]


def test_con_un_metodo_sugerido_la_cascada_ya_no_pregunta(base_real):
    respuestas = {
        "hay_compraventa": False,
        "hay_identicas_aceptadas": False,
        "hay_similares_aceptadas": False,
        "invertir_4_5": False,
        "hay_reventa_mx_90d": True,
    }

    resultado = inferir(base_real, FACTURA | respuestas)

    assert resultado.hechos["metodo_sugerido"] == 4
    assert resultado.completo
