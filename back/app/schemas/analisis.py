"""Contrato de datos del análisis (docs/contrato-facturia.md).

`Factura` es el JSON que produce FacturIA o que se captura a mano. `Operacion` identifica la
importación (RFC, fracción y mercancía) y no la usa el motor. Las respuestas del usuario viajan
aparte y el motor las valida contra el catálogo de hechos.
"""

from datetime import date, datetime
from decimal import Decimal
from typing import Annotated, Any, Literal

from pydantic import BaseModel, BeforeValidator, ConfigDict, Field

from app.models import Analisis, EstadoAnalisis

VERSION_CONTRATO = "1.1"
# Versiones que se siguen aceptando. La 1.0 no trae el bloque `operacion`.
VERSIONES_CONTRATO = ("1.0", "1.1")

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


def _normalizar_rfc(valor: Any) -> Any:
    return valor.strip().upper() if isinstance(valor, str) else valor


def _recortar(valor: Any) -> Any:
    return valor.strip() if isinstance(valor, str) else valor


class Operacion(BaseModel):
    """Datos que identifican la operación. No son hechos del motor: no cambian el resultado."""

    model_config = ConfigDict(extra="forbid")

    # Persona moral (12) o física (13): 3 o 4 letras, fecha AAMMDD y homoclave.
    rfc_importador: Annotated[
        str,
        BeforeValidator(_normalizar_rfc),
        Field(pattern=r"^[A-ZÑ&]{3,4}\d{6}[A-Z0-9]{3}$"),
    ]
    # Ocho dígitos (0000.00.00) y, en su caso, el NICO de dos dígitos.
    fraccion_arancelaria: Annotated[
        str, BeforeValidator(_recortar), Field(pattern=r"^\d{4}\.\d{2}\.\d{2}( ?\d{2})?$")
    ]
    descripcion_mercancia: Annotated[
        str, BeforeValidator(_recortar), Field(min_length=1, max_length=300)
    ]
    fecha_entrada: date | None = None


class AnalisisCrear(BaseModel):
    model_config = ConfigDict(extra="forbid")

    version_contrato: Literal[VERSIONES_CONTRATO] = VERSION_CONTRATO
    operacion: Operacion | None = None
    factura: Factura
    respuestas: dict[str, Any] = Field(default_factory=dict)


class AnalisisResponder(BaseModel):
    model_config = ConfigDict(extra="forbid")

    # Un valor null borra una respuesta anterior del borrador.
    respuestas: dict[str, Any] = Field(min_length=1)


class AnalisisLeer(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    folio: str | None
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
    folio: str | None
    usuario_id: int
    usuario_nombre: str
    rfc_importador: str | None
    descripcion_mercancia: str | None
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
        operacion = analisis.entrada.get("operacion") or {}
        return cls(
            id=analisis.id,
            folio=analisis.folio,
            usuario_id=analisis.usuario_id,
            usuario_nombre=analisis.usuario.nombre,
            rfc_importador=operacion.get("rfc_importador"),
            descripcion_mercancia=operacion.get("descripcion_mercancia"),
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


class EventoLeer(BaseModel):
    """Renglón de la bitácora: cuándo, quién (una persona o SEVA), qué y cómo."""

    creado_en: datetime
    quien: str
    que: str
    como: str


class PaginaAnalisis(BaseModel):
    elementos: list[AnalisisResumen]
    total: int
    pagina: int
    tamano: int
