from __future__ import annotations

from datetime import datetime
from decimal import Decimal
from enum import StrEnum
from typing import TYPE_CHECKING, Any

from sqlalchemy import JSON, Enum, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.db import Base
from app.models.tipos import DecimalTexto, FechaUTC, ahora_utc

if TYPE_CHECKING:
    from app.models.evento import EventoAnalisis
    from app.models.usuario import Usuario


PREFIJO_FOLIO = "SEVA"


def formato_folio(anio: int, consecutivo: int) -> str:
    return f"{PREFIJO_FOLIO}-{anio}-{consecutivo:04d}"


class EstadoAnalisis(StrEnum):
    borrador = "borrador"
    completo = "completo"


class Analisis(Base):
    __tablename__ = "analisis"

    id: Mapped[int] = mapped_column(primary_key=True)
    # SEVA-AAAA-NNNN: consecutivo por año de creación. Nulo solo en bases anteriores al folio.
    folio: Mapped[str | None] = mapped_column(String(20), unique=True, index=True)
    usuario_id: Mapped[int] = mapped_column(ForeignKey("usuarios.id"), index=True)
    estado: Mapped[EstadoAnalisis] = mapped_column(
        Enum(EstadoAnalisis, native_enum=False, length=20), default=EstadoAnalisis.borrador
    )
    # Factura y respuestas tal como se capturaron.
    entrada: Mapped[dict[str, Any]] = mapped_column(JSON)
    # Salida completa del motor (método, cálculo, notas y traza).
    resultado: Mapped[dict[str, Any] | None] = mapped_column(JSON)
    metodo_sugerido: Mapped[int | None] = mapped_column(index=True)
    valor_aduana_mxn: Mapped[Decimal | None] = mapped_column(DecimalTexto)
    version_base: Mapped[str] = mapped_column(String(20))
    creado_en: Mapped[datetime] = mapped_column(FechaUTC, default=ahora_utc, index=True)
    actualizado_en: Mapped[datetime] = mapped_column(
        FechaUTC, default=ahora_utc, onupdate=ahora_utc
    )

    usuario: Mapped[Usuario] = relationship(back_populates="analisis")
    eventos: Mapped[list[EventoAnalisis]] = relationship(
        back_populates="analisis", order_by="EventoAnalisis.id"
    )
