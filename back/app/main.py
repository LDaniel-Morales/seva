from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import sessionmaker

from app import models  # noqa: F401  (registra los modelos en Base.metadata)
from app.api import analisis, auth, conocimiento, estadisticas, health, usuarios
from app.core.config import Settings, get_settings
from app.core.db import Base, crear_engine
from app.core.migraciones import migrar
from app.core.seguridad import LONGITUD_MINIMA_SECRETO
from app.motor.base import cargar_base


def crear_app(settings: Settings | None = None) -> FastAPI:
    settings = settings or get_settings()

    @asynccontextmanager
    async def lifespan(app: FastAPI) -> AsyncIterator[None]:
        if len(settings.jwt_secreto or "") < LONGITUD_MINIMA_SECRETO:
            raise RuntimeError(
                f"Configura SEVA_JWT_SECRETO con al menos {LONGITUD_MINIMA_SECRETO} caracteres."
            )
        # Si la base de conocimiento es inválida, la app no arranca.
        app.state.base = cargar_base(settings.ruta_base_conocimiento)
        engine = crear_engine(settings.database_url)
        Base.metadata.create_all(engine)
        migrar(engine)
        app.state.sesiones = sessionmaker(engine, expire_on_commit=False)
        yield
        engine.dispose()

    app = FastAPI(title=settings.nombre_app, version="0.1.0", lifespan=lifespan)
    app.state.settings = settings
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origenes,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    app.include_router(health.router)
    app.include_router(auth.router)
    app.include_router(analisis.router)
    app.include_router(usuarios.router)
    app.include_router(estadisticas.router)
    app.include_router(conocimiento.router)
    return app


app = crear_app()
