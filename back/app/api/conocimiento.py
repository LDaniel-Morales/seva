from dataclasses import asdict

from fastapi import APIRouter
from pydantic import BaseModel

from app.core.dependencias import BaseActual, UsuarioActual

router = APIRouter(prefix="/conocimiento", tags=["base de conocimiento"])


class AyudaPregunta(BaseModel):
    simple: str
    articulo: str
    ejemplo: str | None


class ReglaRelacionada(BaseModel):
    id: str
    nombre: str
    modulo: str
    fundamento: str
    explicacion: str


class PreguntaCatalogo(BaseModel):
    """Hecho que contesta el usuario, para consultarlo fuera de un análisis."""

    hecho: str
    texto: str
    tipo: str
    capa: str
    dominio: list | None
    ayuda: AyudaPregunta | None
    # Reglas cuyas condiciones usan este hecho, en orden de prioridad.
    reglas: list[ReglaRelacionada]


class Supuesto(BaseModel):
    id: str
    tema: str
    decision: str


class VersionBase(BaseModel):
    version: str
    fecha: str | None
    estado: str | None
    reglas: int
    hechos: int
    supuestos: list[Supuesto]


@router.get("/version")
def version(_: UsuarioActual, base: BaseActual) -> VersionBase:
    return VersionBase(
        version=base.version,
        fecha=base.fecha,
        estado=base.estado,
        reglas=len(base.reglas),
        hechos=len(base.hechos),
        supuestos=[Supuesto(**supuesto) for supuesto in base.supuestos],
    )


@router.get("/preguntas")
def preguntas(_: UsuarioActual, base: BaseActual) -> list[PreguntaCatalogo]:
    """Catálogo de preguntas en el orden del YAML, con su ayuda y las reglas que las usan."""
    return [
        PreguntaCatalogo(
            hecho=hecho.id,
            texto=hecho.pregunta or hecho.id,
            tipo=hecho.tipo,
            capa=hecho.capa,
            dominio=list(hecho.dominio) if hecho.dominio else None,
            ayuda=AyudaPregunta(**asdict(hecho.ayuda)) if hecho.ayuda else None,
            reglas=[
                ReglaRelacionada(
                    id=regla.id,
                    nombre=regla.nombre,
                    modulo=regla.modulo,
                    fundamento=regla.fundamento,
                    explicacion=regla.explicacion,
                )
                for regla in base.reglas
                if any(condicion.hecho == hecho.id for condicion in regla.si)
            ],
        )
        for hecho in base.hechos.values()
        if hecho.fuente == "usuario"
    ]
