from datetime import UTC, datetime
from decimal import Decimal

from sqlalchemy import DateTime, String
from sqlalchemy.types import TypeDecorator


def ahora_utc() -> datetime:
    return datetime.now(UTC)


class DecimalTexto(TypeDecorator):
    """Guarda un Decimal como texto para no perder precisión (SQLite no tiene decimal nativo)."""

    impl = String(50)
    cache_ok = True

    def process_bind_param(self, valor, dialect):
        if valor is None:
            return None
        if not isinstance(valor, Decimal):
            raise TypeError("DecimalTexto solo acepta Decimal")
        return str(valor)

    def process_result_value(self, valor, dialect):
        return None if valor is None else Decimal(valor)


class FechaUTC(TypeDecorator):
    """Guarda fechas en UTC y las devuelve con zona horaria (SQLite la descarta al guardar)."""

    impl = DateTime
    cache_ok = True

    def process_bind_param(self, valor, dialect):
        if valor is None:
            return None
        if valor.tzinfo is None:
            raise TypeError("FechaUTC requiere una fecha con zona horaria")
        return valor.astimezone(UTC).replace(tzinfo=None)

    def process_result_value(self, valor, dialect):
        return None if valor is None else valor.replace(tzinfo=UTC)
