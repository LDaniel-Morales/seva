from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.db import Base
from app.models.tipos import FechaUTC, ahora_utc

if TYPE_CHECKING:
    from app.models.analisis import Analisis
    from app.models.usuario import Usuario


class EventoAnalisis(Base):
    """Bitácora de una valoración: quién hizo qué, cuándo y cómo. La escriben los servicios."""

    __tablename__ = "eventos_analisis"

    id: Mapped[int] = mapped_column(primary_key=True)
    analisis_id: Mapped[int] = mapped_column(ForeignKey("analisis.id"), index=True)
    # Nulo cuando el evento lo produce SEVA (el motor de reglas).
    usuario_id: Mapped[int | None] = mapped_column(ForeignKey("usuarios.id"))
    que: Mapped[str] = mapped_column(String(200))
    como: Mapped[str] = mapped_column(String(80))
    creado_en: Mapped[datetime] = mapped_column(FechaUTC, default=ahora_utc)

    analisis: Mapped[Analisis] = relationship(back_populates="eventos")
    usuario: Mapped[Usuario | None] = relationship()
