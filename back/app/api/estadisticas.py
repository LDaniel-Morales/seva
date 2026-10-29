from fastapi import APIRouter
from pydantic import BaseModel

from app.core.dependencias import SesionDB, UsuarioActual
from app.schemas.analisis import AnalisisResumen
from app.services.analisis import resumir_analisis

router = APIRouter(prefix="/estadisticas", tags=["estadísticas"])


class ConteoMetodo(BaseModel):
    metodo: int
    total: int


class ResumenEstadisticas(BaseModel):
    total: int
    borradores: int
    completos: int
    # Distribución de los análisis completos por método sugerido (1 a 6).
    por_metodo: list[ConteoMetodo]
    ultimos: list[AnalisisResumen]


@router.get("/resumen")
def resumen(usuario: UsuarioActual, sesion: SesionDB) -> ResumenEstadisticas:
    """Panel de inicio: un aduanero ve sus números; el admin, los de todos."""
    datos = resumir_analisis(sesion, usuario)
    return ResumenEstadisticas(
        total=datos.total,
        borradores=datos.borradores,
        completos=datos.completos,
        por_metodo=[ConteoMetodo(metodo=m, total=n) for m, n in datos.por_metodo.items()],
        ultimos=[AnalisisResumen.desde(analisis) for analisis in datos.ultimos],
    )
