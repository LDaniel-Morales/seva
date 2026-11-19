def test_el_catalogo_de_preguntas_trae_ayuda_y_reglas(client, con_sesion):
    _, encabezados = con_sesion()

    respuesta = client.get("/conocimiento/preguntas", headers=encabezados)

    assert respuesta.status_code == 200
    preguntas = {p["hecho"]: p for p in respuesta.json()}
    compraventa = preguntas["hay_compraventa"]
    assert compraventa["texto"].startswith("¿La mercancía fue comprada")
    assert compraventa["capa"] == "C1"
    assert compraventa["ayuda"]["articulo"] == "Art. 64 LA"
    assert "C1-F0-01" in [regla["id"] for regla in compraventa["reglas"]]
    assert preguntas["restriccion_tipo"]["dominio"] == ["ley", "zona", "no_sustancial", "otra"]


def test_el_catalogo_solo_trae_hechos_de_usuario_en_orden(client, con_sesion, base_real):
    _, encabezados = con_sesion()

    hechos = [p["hecho"] for p in client.get("/conocimiento/preguntas", headers=encabezados).json()]

    de_usuario = [h.id for h in base_real.hechos.values() if h.fuente == "usuario"]
    assert hechos == de_usuario
    assert "precio_total" not in hechos
    assert "metodo_sugerido" not in hechos


def test_el_catalogo_requiere_sesion(client):
    assert client.get("/conocimiento/preguntas").status_code == 401
