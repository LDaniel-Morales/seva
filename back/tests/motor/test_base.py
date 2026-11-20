import pytest
from fastapi.testclient import TestClient

from app.core.config import Settings
from app.main import crear_app
from app.motor.base import BaseConocimientoInvalida, cargar_base, construir_base


def errores_de(datos) -> list[str]:
    with pytest.raises(BaseConocimientoInvalida) as error:
        construir_base(datos)
    return error.value.errores


def test_carga_la_base_real(base_real):
    assert base_real.version == "0.1.3"
    assert len(base_real.reglas) == 50
    assert len(base_real.hechos) == 54


def test_ordena_por_prioridad_y_conserva_el_orden_del_yaml_en_empates(base_real):
    prioridades = [regla.prioridad for regla in base_real.reglas]
    assert prioridades == sorted(prioridades, reverse=True)

    empatadas = [regla.id for regla in base_real.reglas if regla.prioridad == 95]
    assert empatadas == ["C1-F1-00", "C1-F1-01", "C1-F1-02"]


def test_acepta_la_base_minima(base_minima):
    base = construir_base(base_minima)

    assert [regla.id for regla in base.reglas] == ["R-1", "R-2"]


def test_reporta_hecho_inexistente_en_condicion(base_minima):
    base_minima["reglas"][0]["si"][0]["hecho"] = "hay_venta"

    assert any("'hay_venta'" in error for error in errores_de(base_minima))


def test_reporta_operador_invalido(base_minima):
    base_minima["reglas"][0]["si"][0]["op"] = "igual"

    assert any("operador 'igual'" in error for error in errores_de(base_minima))


def test_reporta_valor_fuera_del_dominio(base_minima):
    base_minima["reglas"][0]["si"] = [{"hecho": "incoterm", "op": "in", "valor": ["EXW", "FOX"]}]

    assert any("'FOX' no está en el dominio" in error for error in errores_de(base_minima))


def test_reporta_operador_de_lista_sobre_hecho_no_lista(base_minima):
    base_minima["reglas"][0]["si"] = [{"hecho": "hay_compraventa", "op": "vacio"}]

    assert any("solo aplica a hechos de tipo lista" in e for e in errores_de(base_minima))


def test_reporta_regla_sin_fundamento(base_minima):
    del base_minima["reglas"][0]["fundamento"]

    assert any("falta 'fundamento'" in error for error in errores_de(base_minima))


def test_reporta_asignacion_a_hecho_de_entrada(base_minima):
    base_minima["reglas"][0]["entonces"] = [
        {"accion": "asignar", "hecho": "hay_compraventa", "valor": True}
    ]

    assert any("solo puede modificar hechos derivados" in e for e in errores_de(base_minima))


def test_reporta_expresion_con_hecho_inexistente(base_minima):
    base_minima["reglas"][1]["entonces"][0]["expr"] = "precio_total + gastos"

    assert any("usa 'gastos'" in error for error in errores_de(base_minima))


def test_reporta_expresion_no_permitida(base_minima):
    base_minima["reglas"][1]["entonces"][0]["expr"] = "__import__('os')"

    assert any("no permitida" in error for error in errores_de(base_minima))


def test_reporta_metodo_fuera_de_rango(base_minima):
    base_minima["reglas"][0]["entonces"][0]["metodo"] = 7

    assert any("método del 1 al 6" in error for error in errores_de(base_minima))


def test_reporta_ids_duplicados(base_minima):
    base_minima["reglas"].append(dict(base_minima["reglas"][0]))
    base_minima["hechos"].append(dict(base_minima["hechos"][0]))

    errores = errores_de(base_minima)

    assert any("regla 'R-1' está duplicada" in error for error in errores)
    assert any("hecho 'hay_compraventa' está duplicado" in error for error in errores)


def test_reporta_hecho_del_motor_faltante(base_minima):
    base_minima["hechos"] = [h for h in base_minima["hechos"] if h["id"] != "incrementables"]

    assert any("'incrementables'" in error for error in errores_de(base_minima))


def test_todo_hecho_de_usuario_de_la_base_real_tiene_ayuda(base_real):
    sin_ayuda = [h.id for h in base_real.hechos.values() if h.fuente == "usuario" and not h.ayuda]

    assert sin_ayuda == []


def test_reporta_hecho_de_usuario_sin_ayuda(base_minima):
    del base_minima["hechos"][0]["ayuda"]

    assert any("requiere ayuda" in error for error in errores_de(base_minima))


@pytest.mark.parametrize(
    ("ayuda", "mensaje"),
    [
        ({"simple": "Texto"}, "requiere articulo"),
        ({"articulo": "Art. 64 LA"}, "requiere simple"),
        ({"simple": "Texto", "articulo": "Art. 64", "fuente": "x"}, "campos de ayuda desconocidos"),
        ("Texto suelto", "debe tener simple"),
    ],
)
def test_reporta_ayuda_incompleta(base_minima, ayuda, mensaje):
    base_minima["hechos"][0]["ayuda"] = ayuda

    assert any(mensaje in error for error in errores_de(base_minima))


def test_reporta_ayuda_en_un_hecho_que_no_es_de_usuario(base_minima):
    base_minima["hechos"][1]["ayuda"] = {"simple": "Texto", "articulo": "Art. 65 LA"}

    assert any("solo los hechos de usuario" in error for error in errores_de(base_minima))


def test_reporta_todos_los_errores_juntos(base_minima):
    base_minima["reglas"][0]["si"][0]["op"] = "igual"
    del base_minima["reglas"][1]["explicacion"]

    assert len(errores_de(base_minima)) == 2


def test_reporta_archivo_inexistente(tmp_path):
    with pytest.raises(BaseConocimientoInvalida, match="no existe"):
        cargar_base(tmp_path / "no-existe.yaml")


def test_la_app_no_arranca_con_una_base_invalida(tmp_path):
    ruta = tmp_path / "base.yaml"
    ruta.write_text("meta: {}\n", encoding="utf-8")
    app = crear_app(Settings(ruta_base_conocimiento=ruta, jwt_secreto="x" * 32))

    with pytest.raises(BaseConocimientoInvalida), TestClient(app):
        pass


def test_la_app_carga_la_base_al_arrancar(client):
    assert client.app.state.base.version == "0.1.3"
