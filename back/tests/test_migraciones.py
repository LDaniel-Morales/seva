from sqlalchemy import inspect, text

from app.core.db import Base, crear_engine
from app.core.migraciones import migrar

# Tabla `analisis` como estaba antes del folio (sprint 4).
TABLA_ANTERIOR = """
CREATE TABLE analisis (
    id INTEGER PRIMARY KEY,
    usuario_id INTEGER,
    estado VARCHAR(20),
    entrada JSON,
    resultado JSON,
    metodo_sugerido INTEGER,
    valor_aduana_mxn VARCHAR(50),
    version_base VARCHAR(20),
    creado_en DATETIME,
    actualizado_en DATETIME
)
"""


def test_agrega_el_folio_y_numera_por_anio_en_orden_de_creacion(tmp_path):
    engine = crear_engine(f"sqlite:///{tmp_path / 'anterior.db'}")
    with engine.begin() as conexion:
        conexion.execute(text(TABLA_ANTERIOR))
        for id_, creado in [
            (1, "2026-11-02 10:00:00"),
            (2, "2025-12-30 09:00:00"),
            (3, "2026-10-01 08:00:00"),
        ]:
            conexion.execute(
                text("INSERT INTO analisis (id, creado_en) VALUES (:id, :creado)"),
                {"id": id_, "creado": creado},
            )

    migrar(engine)
    migrar(engine)  # una segunda vez no cambia nada

    with engine.connect() as conexion:
        folios = dict(conexion.execute(text("SELECT id, folio FROM analisis")).all())
    assert folios == {1: "SEVA-2026-0002", 2: "SEVA-2025-0001", 3: "SEVA-2026-0001"}
    indices = {i["name"]: i["unique"] for i in inspect(engine).get_indexes("analisis")}
    assert indices["ix_analisis_folio"]
    engine.dispose()


def test_no_hace_nada_en_una_base_nueva():
    engine = crear_engine("sqlite://")
    Base.metadata.create_all(engine)

    migrar(engine)

    columnas = [c["name"] for c in inspect(engine).get_columns("analisis")]
    assert columnas.count("folio") == 1
    engine.dispose()
