def conteo(respuesta) -> dict[int, int]:
    return {fila["metodo"]: fila["total"] for fila in respuesta.json()["por_metodo"]}


def test_resumen_del_aduanero(client, escenario):
    respuesta = client.get("/estadisticas/resumen", headers=escenario["ana"][1])

    cuerpo = respuesta.json()
    assert respuesta.status_code == 200
    assert (cuerpo["total"], cuerpo["borradores"], cuerpo["completos"]) == (3, 1, 2)
    assert conteo(respuesta) == {1: 2, 2: 0, 3: 0, 4: 0, 5: 0, 6: 0}
    assert [a["id"] for a in cuerpo["ultimos"]] == [
        escenario["ids"]["ana_completo_2"],
        escenario["ids"]["ana_completo_1"],
        escenario["ids"]["ana_borrador"],
    ]


def test_el_admin_ve_los_numeros_de_todos(client, escenario):
    cuerpo = client.get("/estadisticas/resumen", headers=escenario["admin"]).json()

    assert (cuerpo["total"], cuerpo["borradores"], cuerpo["completos"]) == (4, 2, 2)


def test_resumen_sin_analisis(client, con_sesion):
    _, encabezados = con_sesion()

    cuerpo = client.get("/estadisticas/resumen", headers=encabezados).json()

    assert (cuerpo["total"], cuerpo["ultimos"]) == (0, [])
    assert sum(fila["total"] for fila in cuerpo["por_metodo"]) == 0


def test_version_de_la_base(client, con_sesion):
    _, encabezados = con_sesion()

    cuerpo = client.get("/conocimiento/version", headers=encabezados).json()

    assert cuerpo["version"] == "0.1.3"
    assert (cuerpo["reglas"], cuerpo["hechos"]) == (50, 54)
    assert [s["id"] for s in cuerpo["supuestos"]] == ["SP-01", "SP-02", "SP-03", "SP-04"]
    assert cuerpo["estado"].startswith("Borrador")


def test_requieren_sesion(client):
    assert client.get("/estadisticas/resumen").status_code == 401
    assert client.get("/conocimiento/version").status_code == 401
