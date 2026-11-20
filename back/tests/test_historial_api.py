import pytest


def ids_de(respuesta) -> list[int]:
    return [elemento["id"] for elemento in respuesta.json()["elementos"]]


def test_un_aduanero_ve_solo_los_suyos_del_mas_reciente_al_mas_antiguo(client, escenario):
    ids = escenario["ids"]

    respuesta = client.get("/analisis", headers=escenario["ana"][1])

    assert respuesta.status_code == 200
    assert ids_de(respuesta) == [ids["ana_completo_2"], ids["ana_completo_1"], ids["ana_borrador"]]
    assert respuesta.json()["total"] == 3


def test_el_resumen_trae_los_datos_clave(client, escenario):
    [elemento, *_] = client.get("/analisis", headers=escenario["ana"][1]).json()["elementos"]

    assert elemento["usuario_nombre"] == "ana"
    assert elemento["estado"] == "completo"
    assert elemento["metodo_sugerido"] == 1
    assert elemento["valor_aduana_mxn"] == "127491.000000"
    assert (elemento["precio_total"], elemento["moneda"], elemento["incoterm"]) == (
        "4821.00",
        "EUR",
        "EXW",
    )
    assert "resultado" not in elemento


def test_pagina_los_resultados(client, escenario):
    ids = escenario["ids"]

    respuesta = client.get("/analisis?tamano=2&pagina=2", headers=escenario["ana"][1])

    assert ids_de(respuesta) == [ids["ana_borrador"]]
    assert respuesta.json() | {"elementos": None} == {
        "elementos": None,
        "total": 3,
        "pagina": 2,
        "tamano": 2,
    }


@pytest.mark.parametrize(
    ("consulta", "esperados"),
    [
        ("estado=borrador", ["ana_borrador"]),
        ("estado=completo", ["ana_completo_2", "ana_completo_1"]),
        ("metodo=1", ["ana_completo_2", "ana_completo_1"]),
        ("metodo=4", []),
        ("metodo=pendiente", ["ana_borrador"]),
        ("hasta=2026-09-30", ["ana_borrador"]),
        ("desde=2026-09-15&hasta=2026-09-15", ["ana_borrador"]),
        ("desde=2026-10-01", ["ana_completo_2", "ana_completo_1"]),
    ],
)
def test_filtros(client, escenario, consulta, esperados):
    respuesta = client.get(f"/analisis?{consulta}", headers=escenario["ana"][1])

    assert ids_de(respuesta) == [escenario["ids"][clave] for clave in esperados]


def test_el_admin_ve_todos_y_filtra_por_usuario(client, escenario):
    luis = escenario["luis"][0]

    todos = client.get("/analisis", headers=escenario["admin"])
    de_luis = client.get(f"/analisis?usuario_id={luis.id}", headers=escenario["admin"])

    assert todos.json()["total"] == 4
    assert ids_de(de_luis) == [escenario["ids"]["luis_borrador"]]


def test_un_aduanero_no_puede_ver_los_de_otro_con_el_filtro(client, escenario):
    luis = escenario["luis"][0]

    respuesta = client.get(f"/analisis?usuario_id={luis.id}", headers=escenario["ana"][1])

    assert escenario["ids"]["luis_borrador"] not in ids_de(respuesta)
    assert respuesta.json()["total"] == 3


@pytest.mark.parametrize("consulta", ["tamano=101", "pagina=0", "metodo=7", "estado=otro"])
def test_rechaza_parametros_invalidos(client, escenario, consulta):
    assert client.get(f"/analisis?{consulta}", headers=escenario["ana"][1]).status_code == 422


def test_requiere_sesion(client):
    assert client.get("/analisis").status_code == 401


def test_rechaza_un_metodo_desconocido(client, escenario):
    respuesta = client.get("/analisis?metodo=7", headers=escenario["ana"][1])

    assert respuesta.status_code == 422


def test_busca_por_folio_rfc_o_mercancia(client, con_sesion):
    import json

    from app.core.config import RAIZ_REPO

    caso = json.loads((RAIZ_REPO / "data" / "casos" / "air-power-italcer.json").read_text("utf-8"))
    _, encabezados = con_sesion()

    def crear(rfc, mercancia):
        operacion = {
            "rfc_importador": rfc,
            "fraccion_arancelaria": "8467.19.99",
            "descripcion_mercancia": mercancia,
        }
        cuerpo = {"operacion": operacion, "factura": caso["entrada"]["factura"]}
        return client.post("/analisis", json=cuerpo, headers=encabezados).json()

    italcer = crear("IME140822KQ7", "Equipo neumático")
    laptops = crear("IMP260115AB3", "Computadoras portátiles")

    def buscar(texto):
        respuesta = client.get("/analisis", params={"q": texto}, headers=encabezados)
        return [e["folio"] for e in respuesta.json()["elementos"]]

    assert buscar("ime140822") == [italcer["folio"]]
    assert buscar("PORTÁTILES") == [laptops["folio"]]
    assert buscar(laptops["folio"][-4:]) == [laptops["folio"]]
    assert set(buscar("SEVA-")) == {italcer["folio"], laptops["folio"]}
    assert buscar("no-existe") == []
