"""Ajustes de esquema para bases SQLite creadas antes de un cambio de modelo.

`create_all` crea las tablas que faltan, pero no agrega columnas a las existentes. Cada ajuste
revisa si ya se aplicó, así que correr `migrar` varias veces no cambia nada.
"""

from sqlalchemy import Engine, inspect, text

from app.models.analisis import formato_folio


def migrar(engine: Engine) -> None:
    _agregar_folio(engine)


def _agregar_folio(engine: Engine) -> None:
    """Agrega `analisis.folio` y numera los análisis existentes por año, en orden de creación."""
    inspector = inspect(engine)
    if "analisis" not in inspector.get_table_names():
        return
    if "folio" in {columna["name"] for columna in inspector.get_columns("analisis")}:
        return
    with engine.begin() as conexion:
        conexion.execute(text("ALTER TABLE analisis ADD COLUMN folio VARCHAR(20)"))
        filas = conexion.execute(
            text("SELECT id, creado_en FROM analisis ORDER BY creado_en, id")
        ).all()
        consecutivos: dict[int, int] = {}
        for id_, creado_en in filas:
            anio = int(str(creado_en)[:4])
            consecutivos[anio] = consecutivos.get(anio, 0) + 1
            conexion.execute(
                text("UPDATE analisis SET folio = :folio WHERE id = :id"),
                {"folio": formato_folio(anio, consecutivos[anio]), "id": id_},
            )
        conexion.execute(text("CREATE UNIQUE INDEX ix_analisis_folio ON analisis (folio)"))
