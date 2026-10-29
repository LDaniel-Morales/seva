"""Contrato de datos del análisis (docs/contrato-facturia.md).

`Factura` es el JSON que produce FacturIA o que se captura a mano. Las respuestas del usuario
viajan aparte y el motor las valida contra el catálogo de hechos.
"""

from datetime import date, datetime
from decimal import Decimal
from typing import Annotated, Any, Literal

from pydantic import BaseModel, BeforeValidator, ConfigDict, Field

from app.models import Analisis, EstadoAnalisis

VERSION_CONTRATO = "1.0"

MONEDAS = ("MXN", "USD", "EUR", "otra")
INCOTERMS = ("EXW", "FCA", "FAS", "FOB", "CFR", "CPT", "CIF", "CIP", "DAP", "DPU", "DDP")


def _rechazar_float(valor: Any) -> Any:
    if isinstance(valor, float):
        raise ValueError('los montos se envían como texto ("4821.00"), no como número decimal')
    return valor


# Monto exacto: se recibe como texto o entero y se devuelve como texto.
Monto = Annotated[Decimal, BeforeValidator(_rechazar_float), Field(allow_inf_nan=False)]


class Partida(BaseModel):
    model_config = ConfigDict(extra="forbid")

    descripcion: str = Field(min_length=1)
    cantidad: Monto | None = None
    precio_unitario: Monto | None = None
    importe: Monto | None = None
    origen: str | None = None


class Factura(BaseModel):
    """Hechos con `fuente: factura` del catálogo."""

    model_config = ConfigDict(extra="forbid")

    precio_total: Annotated[Monto, Field(gt=0)]
    moneda: Literal[MONEDAS]
    incoterm: Literal[INCOTERMS]
    fecha_factura: date | None = None
    partidas: list[Partida] | None = None
    embalaje_en_factura: Annotated[Monto, Field(ge=0)] | None = None
    origen_preferencial_declarado: bool | None = None


class AnalisisCrear(BaseModel):
    model_config = ConfigDict(extra="forbid")

    version_contrato: Literal[VERSION_CONTRATO] = VERSION_CONTRATO
    factura: Factura
    respuestas: dict[str, Any] = Field(default_factory=dict)


class AnalisisResponder(BaseModel):
    model_config = ConfigDict(extra="forbid")

    # Un valor null borra una respuesta anterior del borrador.
    respuestas: dict[str, Any] = Field(min_length=1)


class AnalisisLeer(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    usuario_id: int
    estado: EstadoAnalisis
    entrada: dict[str, Any]
    resultado: dict[str, Any] | None
    metodo_sugerido: int | None
    valor_aduana_mxn: Decimal | None
    version_base: str
    creado_en: datetime
    actualizado_en: datetime


class AnalisisResumen(BaseModel):
    """Fila del historial: lo necesario para listar sin cargar el resultado completo."""

    id: int
    usuario_id: int
    usuario_nombre: str
    estado: EstadoAnalisis
    metodo_sugerido: int | None
    valor_aduana_mxn: Decimal | None
    precio_total: Decimal
    moneda: str
    incoterm: str
    version_base: str
    creado_en: datetime
    actualizado_en: datetime

    @classmethod
    def desde(cls, analisis: Analisis) -> "AnalisisResumen":
        factura = analisis.entrada["factura"]
        return cls(
            id=analisis.id,
            usuario_id=analisis.usuario_id,
            usuario_nombre=analisis.usuario.nombre,
            estado=analisis.estado,
            metodo_sugerido=analisis.metodo_sugerido,
            valor_aduana_mxn=analisis.valor_aduana_mxn,
            precio_total=factura["precio_total"],
            moneda=factura["moneda"],
            incoterm=factura["incoterm"],
            version_base=analisis.version_base,
            creado_en=analisis.creado_en,
            actualizado_en=analisis.actualizado_en,
        )


class PaginaAnalisis(BaseModel):
    elementos: list[AnalisisResumen]
    total: int
    pagina: int
    tamano: int
