from fastapi import APIRouter
from pydantic import BaseModel

from app.core.dependencias import BaseActual, UsuarioActual

router = APIRouter(prefix="/conocimiento", tags=["base de conocimiento"])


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
