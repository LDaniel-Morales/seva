from app.core.config import get_settings


def test_health_responde_ok(client):
    respuesta = client.get("/health")

    assert respuesta.status_code == 200
    assert respuesta.json() == {"estado": "ok"}


def test_ruta_base_conocimiento_apunta_al_yaml():
    assert get_settings().ruta_base_conocimiento.is_file()
