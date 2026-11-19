import pytest

from app.models import Rol

NUEVO = {
    "nombre": "Luis Gómez",
    "correo": "Luis@SEVA.mx",
    "contrasena": "contrasena-segura",
    "rol": "aduanero",
}


@pytest.fixture
def admin(con_sesion):
    return con_sesion("admin@seva.mx", Rol.admin)


def test_el_admin_crea_un_usuario(client, admin):
    respuesta = client.post("/usuarios", json=NUEVO, headers=admin[1])

    assert respuesta.status_code == 201
    cuerpo = respuesta.json()
    assert cuerpo["correo"] == "luis@seva.mx"
    assert cuerpo["rol"] == "aduanero"
    assert cuerpo["activo"] is True
    assert "contrasena" not in cuerpo and "hash_contrasena" not in cuerpo


def test_el_nuevo_usuario_puede_iniciar_sesion(client, admin):
    client.post("/usuarios", json=NUEVO, headers=admin[1])

    respuesta = client.post(
        "/auth/login", json={"correo": "luis@seva.mx", "contrasena": "contrasena-segura"}
    )

    assert respuesta.status_code == 200


def test_rechaza_un_correo_repetido(client, admin):
    client.post("/usuarios", json=NUEVO, headers=admin[1])

    respuesta = client.post("/usuarios", json=NUEVO | {"correo": "luis@seva.mx"}, headers=admin[1])

    assert respuesta.status_code == 409
    assert "Ya existe" in respuesta.json()["detail"]


@pytest.mark.parametrize(
    "cambio",
    [{"contrasena": "corta"}, {"correo": "no-es-correo"}, {"rol": "jefe"}, {"nombre": " "}],
)
def test_rechaza_datos_invalidos(client, admin, cambio):
    assert client.post("/usuarios", json=NUEVO | cambio, headers=admin[1]).status_code == 422


def test_lista_los_usuarios_por_nombre(client, admin):
    client.post("/usuarios", json=NUEVO, headers=admin[1])

    nombres = [u["nombre"] for u in client.get("/usuarios", headers=admin[1]).json()]

    assert nombres == ["Luis Gómez", "admin"]


def test_cambia_rol_y_nombre(client, admin):
    usuario_id = client.post("/usuarios", json=NUEVO, headers=admin[1]).json()["id"]

    respuesta = client.patch(
        f"/usuarios/{usuario_id}", json={"rol": "admin", "nombre": "Luis G."}, headers=admin[1]
    )

    assert respuesta.json()["rol"] == "admin"
    assert respuesta.json()["nombre"] == "Luis G."


def test_desactivar_impide_el_login_y_reactivar_lo_permite(client, admin):
    usuario_id = client.post("/usuarios", json=NUEVO, headers=admin[1]).json()["id"]
    credenciales = {"correo": "luis@seva.mx", "contrasena": "contrasena-segura"}

    client.patch(f"/usuarios/{usuario_id}", json={"activo": False}, headers=admin[1])
    desactivado = client.post("/auth/login", json=credenciales)
    client.patch(f"/usuarios/{usuario_id}", json={"activo": True}, headers=admin[1])
    reactivado = client.post("/auth/login", json=credenciales)

    assert desactivado.status_code == 403
    assert reactivado.status_code == 200


@pytest.mark.parametrize("cambio", [{"activo": False}, {"rol": "aduanero"}])
def test_el_admin_no_se_bloquea_a_si_mismo(client, admin, cambio):
    usuario, encabezados = admin

    respuesta = client.patch(f"/usuarios/{usuario.id}", json=cambio, headers=encabezados)

    assert respuesta.status_code == 409


def test_un_usuario_inexistente_responde_404(client, admin):
    assert (
        client.patch("/usuarios/999", json={"activo": False}, headers=admin[1]).status_code == 404
    )


def test_no_existe_ruta_para_borrar(client, admin):
    assert client.delete("/usuarios/1", headers=admin[1]).status_code == 405


def test_un_aduanero_recibe_403(client, con_sesion):
    _, aduanero = con_sesion()

    assert client.get("/usuarios", headers=aduanero).status_code == 403
    assert client.post("/usuarios", json=NUEVO, headers=aduanero).status_code == 403
    assert client.patch("/usuarios/1", json={"activo": False}, headers=aduanero).status_code == 403


def test_la_lista_incluye_cuantas_valoraciones_tiene_cada_usuario(client, escenario):
    usuarios = client.get("/usuarios", headers=escenario["admin"]).json()

    conteos = {u["correo"]: u["valoraciones"] for u in usuarios}
    assert conteos == {"admin@seva.mx": 0, "ana@seva.mx": 3, "luis@seva.mx": 1}
