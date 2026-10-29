"""Configuración de la API leída de variables de entorno (prefijo SEVA_) o de back/.env."""

from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

RAIZ_REPO = Path(__file__).resolve().parents[3]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="SEVA_", env_file=".env", extra="ignore")

    nombre_app: str = "SEVA"
    database_url: str = "sqlite:///./seva.db"
    ruta_base_conocimiento: Path = RAIZ_REPO / "knowledge" / "base_conocimiento.yaml"
    cors_origenes: list[str] = ["http://localhost:5173"]
    # Obligatorio para arrancar; se valida en el lifespan de la app (ver main.py).
    jwt_secreto: str | None = None
    jwt_minutos: int = 480


@lru_cache
def get_settings() -> Settings:
    return Settings()
