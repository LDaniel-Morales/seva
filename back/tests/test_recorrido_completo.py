"""Recorrido de punta a punta por la API, como lo hace el asistente (E14-T70).

Login → paso 1 (operación, factura y tipo de cambio) → una respuesta a la vez, siempre la
primera pregunta pendiente del motor → resultado → "Guardar valoración" → historial. Usa la
base de conocimiento real y los casos de `data/casos/`.
"""

import json

import pytest

from app.core.config import RAIZ_REPO

CASOS = RAIZ_REPO / "data" / "casos"

OPERACION = {
    "rfc_importador": "IME140822KQ7",
    "fraccion_arancelaria": "8467.19.99",
    "descripcion_mercancia": "Equipo neumático",
}


def cargar_caso(nombre: str) -> dict:
    return json.loads((CASOS / f"{nombre}.json").read_text(encoding="utf-8"))


def recorrer(client, encabezados, caso: dict) -> tuple[dict, list[str]]:
    """Contesta como el asistente y devuelve la valoración final y las capas preguntadas."""
    entrada = caso["entrada"]
    respuestas = entrada["respuestas"]
    paso_1 = {"tipo_cambio": respuestas["tipo_cambio"]} if "tipo_cambio" in respuestas else {}
    creada = client.post(
        "/analisis",
        headers=encabezados,
        json={
            "version_contrato": "1.1",
            "operacion": OPERACION,
            "factura": entrada["factura"],
            "respuestas": paso_1,
        },
    )
    assert creada.status_code == 201, creada.text
    analisis = creada.json()
    assert analisis["folio"].startswith("SEVA-")

    capas = []
    for _ in range(60):
        pendientes = analisis["resultado"]["preguntas_pendientes"]
        if not pendientes:
            break
        siguiente = pendientes[0]
        capas.append(siguiente["capa"])
        hecho = siguiente["hecho"]
        # La Capa 2 se contesta en un solo formulario; la aplicabilidad, una a la vez.
        lote = (
            {p["hecho"]: respuestas[p["hecho"]] for p in pendientes}
            if siguiente["capa"] == "C2"
            else {hecho: respuestas[hecho]}
        )
        respuesta = client.patch(
            f"/analisis/{analisis['id']}", headers=encabezados, json={"respuestas": lote}
        )
        assert respuesta.status_code == 200, respuesta.text
        analisis = respuesta.json()
    else:
        pytest.fail("El asistente no terminó")
    return analisis, capas


def test_caso_air_power_de_punta_a_punta(client, con_sesion):
    _, encabezados = con_sesion()
    caso = cargar_caso("air-power-italcer")
    esperado = caso["esperado"]

    analisis, capas = recorrer(client, encabezados, caso)

    # Primero la aplicabilidad y después el cálculo, nunca al revés.
    assert capas[0] == "C1"
    assert "C2" in capas
    assert capas.index("C2") > max(i for i, capa in enumerate(capas) if capa == "C1")

    resultado = analisis["resultado"]
    assert analisis["estado"] == "borrador"  # el motor terminó, pero falta guardarla
    assert resultado["estado"] == "completo"
    assert resultado["metodo_sugerido"] == 1
    assert resultado["metodos_descartados"] == []
    assert resultado["valor_aduana"]["moneda_factura"] == esperado["valor_aduana_moneda_factura"]
    assert analisis["valor_aduana_mxn"].startswith(esperado["valor_aduana_mxn"])
    # El embalaje ya facturado no se vuelve a sumar y se emite la nota de origen preferencial.
    conceptos = [ajuste["concepto"] for ajuste in resultado["incrementables"]]
    assert sorted(conceptos) == sorted(esperado["conceptos_incrementables"])
    assert "embalaje_no_incluido" not in conceptos
    notas = " ".join(nota["texto"] for nota in resultado["notas"]).lower()
    for fragmento in esperado["notas_contienen"]:
        assert fragmento in notas

    guardada = client.post(f"/analisis/{analisis['id']}/concluir", headers=encabezados)
    assert guardada.status_code == 200, guardada.text
    assert guardada.json()["estado"] == "completo"

    historial = client.get("/analisis", headers=encabezados).json()
    fila = next(f for f in historial["elementos"] if f["id"] == analisis["id"])
    assert fila["estado"] == "completo"
    assert fila["folio"] == analisis["folio"]
    assert fila["metodo_sugerido"] == 1
    assert fila["rfc_importador"] == OPERACION["rfc_importador"]

    # Concluida, ya no admite cambios.
    cambio = client.patch(
        f"/analisis/{analisis['id']}",
        headers=encabezados,
        json={"respuestas": {"hay_compraventa": False}},
    )
    assert cambio.status_code == 409


def test_caso_en_cascada_concluye_metodo_2(client, con_sesion):
    _, encabezados = con_sesion()
    caso = cargar_caso("f1-restriccion-no-permitida-metodo-2")

    analisis, capas = recorrer(client, encabezados, caso)

    # Se descarta el método 1 y se pasa a la cascada sin llegar al cálculo.
    assert "CM" in capas
    assert "C2" not in capas
    resultado = analisis["resultado"]
    assert resultado["metodo_sugerido"] == 2
    assert [d["metodo"] for d in resultado["metodos_descartados"]] == [1]
    assert resultado["valor_aduana"] is None

    guardada = client.post(f"/analisis/{analisis['id']}/concluir", headers=encabezados)
    assert guardada.status_code == 200

    filtrado = client.get("/analisis?metodo=2&estado=completo", headers=encabezados).json()
    assert [f["id"] for f in filtrado["elementos"]] == [analisis["id"]]
