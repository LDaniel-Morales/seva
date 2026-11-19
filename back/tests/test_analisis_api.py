import json

import pytest

from app.core.config import RAIZ_REPO
from app.models import Rol

CASO = json.loads((RAIZ_REPO / "data" / "casos" / "air-power-italcer.json").read_text("utf-8"))
FACTURA = CASO["entrada"]["factura"]
RESPUESTAS = CASO["entrada"]["respuestas"]
CAPA_1 = {
    clave: RESPUESTAS[clave]
    for clave in (
        "hay_compraventa",
        "restriccion_existe",
        "condicion_existe",
        "reversion_existe",
        "vinculacion_supuestos",
    )
}


@pytest.fixture
def ana(con_sesion):
    return con_sesion()


def crear(client, encabezados, factura=FACTURA, respuestas=None):
    cuerpo = {"factura": factura, "respuestas": respuestas or {}}
    return client.post("/analisis", json=cuerpo, headers=encabezados)


def pendientes_hechos(cuerpo) -> list[str]:
    return [p["hecho"] for p in cuerpo["resultado"]["preguntas_pendientes"]]


def pendientes(respuesta) -> list[str]:
    return [p["hecho"] for p in respuesta.json()["resultado"]["preguntas_pendientes"]]


def test_crea_un_borrador_con_las_preguntas_de_la_capa_1(client, ana):
    usuario, encabezados = ana

    respuesta = crear(client, encabezados)

    assert respuesta.status_code == 201
    cuerpo = respuesta.json()
    assert cuerpo["estado"] == "borrador"
    assert cuerpo["usuario_id"] == usuario.id
    assert cuerpo["entrada"]["version_contrato"] == "1.1"
    assert cuerpo["folio"].startswith("SEVA-")
    assert cuerpo["version_base"] == "0.1.2"
    assert cuerpo["valor_aduana_mxn"] is None
    assert pendientes(respuesta)[0] == "hay_compraventa"


def test_con_todas_las_respuestas_tiene_resultado_pero_sigue_en_borrador(client, ana):
    respuesta = crear(client, ana[1], respuestas=RESPUESTAS)

    cuerpo = respuesta.json()
    assert cuerpo["estado"] == "borrador"
    assert cuerpo["resultado"]["estado"] == "completo"
    assert cuerpo["resultado"]["preguntas_pendientes"] == []
    assert cuerpo["metodo_sugerido"] == 1
    assert cuerpo["valor_aduana_mxn"] == "127491.000000"
    assert cuerpo["resultado"]["valor_aduana"]["moneda_factura"] == "6071.00"


def test_contesta_un_borrador_paso_a_paso(client, ana):
    encabezados = ana[1]
    analisis_id = crear(client, encabezados).json()["id"]

    capa_1 = client.patch(
        f"/analisis/{analisis_id}", json={"respuestas": CAPA_1}, headers=encabezados
    )
    capa_2 = client.patch(
        f"/analisis/{analisis_id}", json={"respuestas": RESPUESTAS}, headers=encabezados
    )

    assert capa_1.status_code == 200
    assert capa_1.json()["metodo_sugerido"] == 1
    assert "tipo_cambio" in pendientes(capa_1)
    assert capa_2.json()["resultado"]["estado"] == "completo"
    assert capa_2.json()["entrada"]["respuestas"]["hay_compraventa"] is True


def test_una_respuesta_null_borra_la_anterior(client, ana):
    encabezados = ana[1]
    analisis_id = crear(client, encabezados, respuestas={"hay_compraventa": False}).json()["id"]

    respuesta = client.patch(
        f"/analisis/{analisis_id}",
        json={"respuestas": {"hay_compraventa": None}},
        headers=encabezados,
    )

    assert "hay_compraventa" not in respuesta.json()["entrada"]["respuestas"]
    assert pendientes(respuesta)[0] == "hay_compraventa"


def test_un_analisis_completo_no_se_modifica(client, ana):
    encabezados = ana[1]
    analisis_id = crear(client, encabezados, respuestas=RESPUESTAS).json()["id"]
    client.post(f"/analisis/{analisis_id}/concluir", headers=encabezados)

    respuesta = client.patch(
        f"/analisis/{analisis_id}", json={"respuestas": {"seguro": "1"}}, headers=encabezados
    )

    assert respuesta.status_code == 409
    assert "análisis nuevo" in respuesta.json()["detail"]


@pytest.mark.parametrize(
    ("respuestas", "mensaje"),
    [
        ({"tipo_cambio": 21.5}, "no float"),
        ({"hay_compraventa": "si"}, "verdadero o falso"),
        ({"precio": "1"}, "no está en el catálogo"),
        ({"precio_total": "1"}, "es un dato de la factura"),
        ({"metodo_sugerido": 1}, "hecho derivado"),
    ],
)
def test_rechaza_respuestas_invalidas(client, ana, respuestas, mensaje):
    respuesta = crear(client, ana[1], respuestas=respuestas)

    assert respuesta.status_code == 422
    assert mensaje in respuesta.json()["detail"]


def test_una_respuesta_invalida_no_altera_el_borrador(client, ana):
    encabezados = ana[1]
    analisis_id = crear(client, encabezados, respuestas={"hay_compraventa": True}).json()["id"]

    client.patch(
        f"/analisis/{analisis_id}", json={"respuestas": {"seguro": 1.5}}, headers=encabezados
    )
    actual = client.get(f"/analisis/{analisis_id}", headers=encabezados).json()

    assert actual["entrada"]["respuestas"] == {"hay_compraventa": True}


def test_rechaza_una_factura_con_monto_decimal(client, ana):
    respuesta = crear(client, ana[1], factura=FACTURA | {"precio_total": 4821.0})

    assert respuesta.status_code == 422


def test_un_aduanero_no_ve_ni_modifica_analisis_ajenos(client, ana, con_sesion):
    analisis_id = crear(client, ana[1]).json()["id"]
    _, otro = con_sesion("luis@seva.mx")

    assert client.get(f"/analisis/{analisis_id}", headers=otro).status_code == 404
    respuesta = client.patch(f"/analisis/{analisis_id}", json={"respuestas": CAPA_1}, headers=otro)
    assert respuesta.status_code == 404


def test_el_admin_ve_y_contesta_analisis_de_otros(client, ana, con_sesion):
    analisis_id = crear(client, ana[1]).json()["id"]
    _, admin = con_sesion("admin@seva.mx", Rol.admin)

    assert client.get(f"/analisis/{analisis_id}", headers=admin).status_code == 200
    respuesta = client.patch(f"/analisis/{analisis_id}", json={"respuestas": CAPA_1}, headers=admin)
    assert respuesta.status_code == 200


def test_requiere_sesion(client):
    assert client.post("/analisis", json={"factura": FACTURA}).status_code == 401
    assert client.get("/analisis/1").status_code == 401


def test_un_analisis_inexistente_responde_404(client, ana):
    assert client.get("/analisis/999", headers=ana[1]).status_code == 404


def test_asigna_folios_consecutivos_por_anio(client, ana, con_sesion):
    _, encabezados_luis = con_sesion("luis@seva.mx")

    folios = [
        crear(client, ana[1]).json()["folio"],
        crear(client, encabezados_luis).json()["folio"],
        crear(client, ana[1]).json()["folio"],
    ]

    anio = folios[0].split("-")[1]
    assert folios == [f"SEVA-{anio}-0001", f"SEVA-{anio}-0002", f"SEVA-{anio}-0003"]


def test_guarda_la_operacion_y_la_muestra_en_el_historial(client, ana):
    operacion = {
        "rfc_importador": "ime140822kq7",
        "fraccion_arancelaria": "8467.19.99",
        "descripcion_mercancia": "Equipo neumático, Air Power a Italcer",
    }
    cuerpo = {"factura": FACTURA, "operacion": operacion, "respuestas": {}}

    creado = client.post("/analisis", json=cuerpo, headers=ana[1]).json()
    fila = client.get("/analisis", headers=ana[1]).json()["elementos"][0]

    assert creado["entrada"]["operacion"]["rfc_importador"] == "IME140822KQ7"
    assert fila["folio"] == creado["folio"]
    assert fila["rfc_importador"] == "IME140822KQ7"
    assert fila["descripcion_mercancia"] == "Equipo neumático, Air Power a Italcer"


def test_rechaza_una_operacion_invalida(client, ana):
    operacion = {
        "rfc_importador": "XX",
        "fraccion_arancelaria": "8467.19.99",
        "descripcion_mercancia": "Equipo",
    }
    cuerpo = {"factura": FACTURA, "operacion": operacion, "respuestas": {}}

    respuesta = client.post("/analisis", json=cuerpo, headers=ana[1])

    assert respuesta.status_code == 422


def _borrador_con_capa_2_parcial(client, encabezados):
    """Capa 1 favorable y Capa 2 casi completa: sigue en borrador porque falta un monto."""
    parciales = {clave: valor for clave, valor in RESPUESTAS.items() if clave != "seguro"}
    return crear(client, encabezados, respuestas=parciales).json()["id"]


def test_corregir_un_filtro_descarta_las_respuestas_que_ya_no_aplican(client, ana):
    analisis_id = _borrador_con_capa_2_parcial(client, ana[1])

    respuesta = client.patch(
        f"/analisis/{analisis_id}",
        json={"respuestas": {"restriccion_existe": True}},
        headers=ana[1],
    )

    cuerpo = respuesta.json()
    guardadas = cuerpo["entrada"]["respuestas"]
    assert respuesta.status_code == 200
    assert guardadas["restriccion_existe"] is True
    # Los demás filtros se siguen preguntando y se conservan; la Capa 2 ya no se pregunta
    # mientras falte el tipo de restricción, así que sus montos se descartan.
    assert guardadas["hay_compraventa"] is True
    assert guardadas["condicion_existe"] is False
    assert "flete_internacional" not in guardadas
    # El tipo de cambio se capturó en el paso 1 y se conserva.
    assert guardadas["tipo_cambio"] == "21.0000"
    assert pendientes(respuesta) == ["restriccion_tipo"]


def test_las_respuestas_vigentes_quedan_en_el_orden_en_que_se_preguntan(client, ana):
    analisis_id = _borrador_con_capa_2_parcial(client, ana[1])

    cuerpo = client.patch(
        f"/analisis/{analisis_id}",
        json={"respuestas": {"condicion_existe": True, "condicion_cuantificable": True}},
        headers=ana[1],
    ).json()

    orden = list(cuerpo["entrada"]["respuestas"])
    assert orden[:6] == [
        "hay_compraventa",
        "restriccion_existe",
        "condicion_existe",
        "reversion_existe",
        "vinculacion_supuestos",
        "condicion_cuantificable",
    ]
    # Con la condición cuantificable, el motor vuelve a pedir los montos de la Capa 2.
    assert "flete_internacional" in orden
    assert pendientes_hechos(cuerpo) == ["condicion_monto", "seguro"]


def test_volver_a_dar_la_misma_respuesta_no_descarta_nada(client, ana):
    analisis_id = _borrador_con_capa_2_parcial(client, ana[1])

    cuerpo = client.patch(
        f"/analisis/{analisis_id}",
        json={"respuestas": {"restriccion_existe": False, "seguro": "25.00"}},
        headers=ana[1],
    ).json()

    assert cuerpo["entrada"]["respuestas"] == RESPUESTAS | {"seguro": "25.00"}
    assert cuerpo["resultado"]["estado"] == "completo"


def test_guardar_la_valoracion_la_concluye(client, ana):
    analisis_id = crear(client, ana[1], respuestas=RESPUESTAS).json()["id"]

    respuesta = client.post(f"/analisis/{analisis_id}/concluir", headers=ana[1])

    assert respuesta.status_code == 200
    assert respuesta.json()["estado"] == "completo"
    assert respuesta.json()["valor_aduana_mxn"] == "127491.000000"


def test_no_se_concluye_con_preguntas_pendientes(client, ana):
    analisis_id = crear(client, ana[1], respuestas=CAPA_1).json()["id"]

    respuesta = client.post(f"/analisis/{analisis_id}/concluir", headers=ana[1])

    assert respuesta.status_code == 409
    assert "Faltan preguntas" in respuesta.json()["detail"]
    assert client.get(f"/analisis/{analisis_id}", headers=ana[1]).json()["estado"] == "borrador"


def test_no_se_concluye_dos_veces(client, ana):
    analisis_id = crear(client, ana[1], respuestas=RESPUESTAS).json()["id"]
    client.post(f"/analisis/{analisis_id}/concluir", headers=ana[1])

    respuesta = client.post(f"/analisis/{analisis_id}/concluir", headers=ana[1])

    assert respuesta.status_code == 409


def test_solo_el_autor_concluye_su_valoracion(client, ana, con_sesion):
    analisis_id = crear(client, ana[1], respuestas=RESPUESTAS).json()["id"]
    _, encabezados_luis = con_sesion("luis@seva.mx")
    _, encabezados_admin = con_sesion("admin@seva.mx", Rol.admin)

    de_luis = client.post(f"/analisis/{analisis_id}/concluir", headers=encabezados_luis)
    del_admin = client.post(f"/analisis/{analisis_id}/concluir", headers=encabezados_admin)

    assert de_luis.status_code == 404
    assert del_admin.status_code == 403


def test_la_bitacora_registra_cada_paso_en_orden(client, ana, con_sesion):
    _, encabezados_admin = con_sesion("admin@seva.mx", Rol.admin)
    parciales = {clave: valor for clave, valor in RESPUESTAS.items() if clave != "seguro"}
    analisis_id = crear(client, ana[1], respuestas=CAPA_1).json()["id"]
    client.patch(f"/analisis/{analisis_id}", json={"respuestas": parciales}, headers=ana[1])
    client.patch(
        f"/analisis/{analisis_id}", json={"respuestas": {"seguro": "25.00"}}, headers=ana[1]
    )
    client.post(f"/analisis/{analisis_id}/concluir", headers=ana[1])

    respuesta = client.get(f"/analisis/{analisis_id}/bitacora", headers=encabezados_admin)

    assert respuesta.status_code == 200
    eventos = [(e["quien"], e["que"], e["como"]) for e in respuesta.json()]
    assert eventos == [
        ("ana", "Creó la valoración", "Asistente web"),
        ("ana", "Capturó los datos de la operación", "Paso 1, Datos de la operación"),
        ("ana", "Respondió 5 preguntas", "Paso 2, Aplicabilidad"),
        ("SEVA", "Determinó el método 1", "Motor de reglas"),
        ("ana", f"Respondió {len(parciales) - 5} preguntas", "Paso 2, Aplicabilidad"),
        ("ana", "Respondió 1 pregunta", "Paso 2, Aplicabilidad"),
        ("SEVA", "Calculó el valor en aduana: 127,491.00 MXN", "Motor de reglas"),
        ("ana", "Guardó la valoración como concluida", "Asistente web"),
    ]
    assert all(e["creado_en"].endswith("Z") for e in respuesta.json())


def test_la_bitacora_registra_las_correcciones(client, ana, con_sesion):
    _, encabezados_admin = con_sesion("admin@seva.mx", Rol.admin)
    analisis_id = crear(client, ana[1], respuestas=CAPA_1).json()["id"]

    client.patch(
        f"/analisis/{analisis_id}", json={"respuestas": {"hay_compraventa": False}}, headers=ana[1]
    )

    eventos = client.get(f"/analisis/{analisis_id}/bitacora", headers=encabezados_admin).json()
    # Sin compraventa el método 1 se descarta; la cascada aún no tiene respuestas.
    assert (eventos[-1]["quien"], eventos[-1]["que"]) == ("ana", "Corrigió 1 respuesta")


def test_solo_el_admin_ve_la_bitacora(client, ana):
    analisis_id = crear(client, ana[1]).json()["id"]

    assert client.get(f"/analisis/{analisis_id}/bitacora", headers=ana[1]).status_code == 403
