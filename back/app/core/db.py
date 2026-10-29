from collections.abc import Iterator

from fastapi import Request
from sqlalchemy import Engine, create_engine
from sqlalchemy.orm import DeclarativeBase, Session
from sqlalchemy.pool import StaticPool


class Base(DeclarativeBase):
    pass


def crear_engine(url: str) -> Engine:
    opciones: dict = {}
    if url.startswith("sqlite"):
        # FastAPI atiende peticiones en varios hilos.
        opciones["connect_args"] = {"check_same_thread": False}
        if url in {"sqlite://", "sqlite:///:memory:"}:
            # Una base en memoria vive en una sola conexión; se comparte entre sesiones.
            opciones["poolclass"] = StaticPool
    return create_engine(url, **opciones)


def get_db(request: Request) -> Iterator[Session]:
    with request.app.state.sesiones() as sesion:
        yield sesion
