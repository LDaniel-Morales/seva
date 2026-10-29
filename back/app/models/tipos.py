from datetime import UTC, datetime
from decimal import Decimal

from sqlalchemy import String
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
