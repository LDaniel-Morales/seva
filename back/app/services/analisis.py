"""Análisis de valoración: crear, contestar preguntas pendientes y consultar.

Un análisis queda en borrador mientras se contesta, aunque el motor ya tenga resultado, y pasa a
completo cuando el usuario lo guarda. La entrada (factura y respuestas) se guarda tal como llegó
y el motor se vuelve a ejecutar
completo con cada respuesta. Las respuestas se guardan en el orden en que se dieron; al
corregir una, se descartan las que ya no aplican. Un análisis completo es inmutable: si cambian
los datos se crea uno nuevo, para saber qué versión de las reglas produjo cada resultado.
"""

from dataclasses import dataclass
from datetime import UTC, date, datetime, time, timedelta
from decimal import Decimal
from typing import Any

from sqlalchemy import Select, func, or_, select
from sqlalchemy.orm import Session, joinedload

from app.models import Analisis, EstadoAnalisis, EventoAnalisis, Rol, Usuario
from app.models.analisis import PREFIJO_FOLIO, formato_folio
from app.models.tipos import ahora_utc
from app.motor import BaseConocimiento, HechosInvalidos, analizar
from app.motor.salida import ESTADO_COMPLETO
from app.schemas.analisis import AnalisisCrear


class AnalisisNoEncontrado(LookupError):
    pass


class AnalisisCompleto(ValueError):
    pass


class AnalisisSinTerminar(ValueError):
    """El motor todavía tiene preguntas pendientes: no hay resultado que guardar."""


class NoEsElAutor(PermissionError):
    pass


def crear_analisis(
    sesion: Session, base: BaseConocimiento, usuario: Usuario, datos: AnalisisCrear
) -> Analisis:
    entrada = datos.model_dump(mode="json", exclude_none=True)
    _validar_respuestas(base, entrada["respuestas"])
    creado_en = ahora_utc()
    analisis = Analisis(
        usuario=usuario, creado_en=creado_en, folio=_siguiente_folio(sesion, creado_en.year)
    )
    _ejecutar(analisis, base, entrada)
    _registrar(analisis, usuario, "Creó la valoración", MEDIO_ASISTENTE)
    _registrar(
        analisis, usuario, "Capturó los datos de la operación", "Paso 1, Datos de la operación"
    )
    if entrada["respuestas"]:
        _registrar_respuestas(analisis, usuario, entrada["respuestas"])
    _registrar_motor(analisis, metodo_anterior=None, valor_anterior=None)
    sesion.add(analisis)
    sesion.commit()
    return analisis


def _siguiente_folio(sesion: Session, anio: int) -> str:
    """Consecutivo anual: SEVA-2026-0001, SEVA-2026-0002… Se reinicia cada año."""
    prefijo = f"{PREFIJO_FOLIO}-{anio}-"
    ultimo = sesion.scalar(
        select(func.max(Analisis.folio)).where(Analisis.folio.like(f"{prefijo}%"))
    )
    consecutivo = int(ultimo.removeprefix(prefijo)) + 1 if ultimo else 1
    return formato_folio(anio, consecutivo)


def obtener_analisis(sesion: Session, usuario: Usuario, analisis_id: int) -> Analisis:
    """Un aduanero solo ve los suyos; el admin ve todos. Lo ajeno se reporta como inexistente."""
    analisis = sesion.get(Analisis, analisis_id)
    if analisis is None or (usuario.rol != Rol.admin and analisis.usuario_id != usuario.id):
        raise AnalisisNoEncontrado(analisis_id)
    return analisis


METODO_PENDIENTE = "pendiente"


@dataclass(frozen=True)
class FiltrosHistorial:
    desde: date | None = None
    hasta: date | None = None
    # 1 a 6, o "pendiente" para los que aún no tienen método.
    metodo: int | str | None = None
    estado: EstadoAnalisis | None = None
    # Solo lo usa el admin; un aduanero siempre ve únicamente los suyos.
    usuario_id: int | None = None
    # Texto libre: busca en el folio, el RFC del importador y la descripción de la mercancía.
    q: str | None = None


def consulta_visible(usuario: Usuario, usuario_id: int | None = None) -> Select:
    """Análisis que el usuario puede ver: los suyos, o todos (o los de usuario_id) si es admin."""
    consulta = select(Analisis)
    if usuario.rol != Rol.admin:
        return consulta.where(Analisis.usuario_id == usuario.id)
    if usuario_id is not None:
        consulta = consulta.where(Analisis.usuario_id == usuario_id)
    return consulta


def listar_analisis(
    sesion: Session, usuario: Usuario, filtros: FiltrosHistorial, pagina: int, tamano: int
) -> tuple[list[Analisis], int]:
    consulta = consulta_visible(usuario, filtros.usuario_id)
    # Las fechas se interpretan como días completos en UTC.
    if filtros.desde:
        consulta = consulta.where(Analisis.creado_en >= _inicio_del_dia(filtros.desde))
    if filtros.hasta:
        siguiente = _inicio_del_dia(filtros.hasta) + timedelta(days=1)
        consulta = consulta.where(Analisis.creado_en < siguiente)
    if filtros.metodo == METODO_PENDIENTE:
        consulta = consulta.where(Analisis.metodo_sugerido.is_(None))
    elif filtros.metodo is not None:
        consulta = consulta.where(Analisis.metodo_sugerido == int(filtros.metodo))
    if filtros.q and filtros.q.strip():
        consulta = consulta.where(_coincide_texto(filtros.q.strip()))
    if filtros.estado is not None:
        consulta = consulta.where(Analisis.estado == filtros.estado)

    total = sesion.scalar(select(func.count()).select_from(consulta.subquery()))
    elementos = sesion.scalars(
        consulta.options(joinedload(Analisis.usuario))
        .order_by(Analisis.creado_en.desc(), Analisis.id.desc())
        .offset((pagina - 1) * tamano)
        .limit(tamano)
    ).all()
    return list(elementos), total


@dataclass(frozen=True)
class Resumen:
    total: int
    borradores: int
    completos: int
    # Método sugerido (1 a 6) → análisis completos que lo concluyeron.
    por_metodo: dict[int, int]
    ultimos: list[Analisis]


def resumir_analisis(sesion: Session, usuario: Usuario, cuantos_ultimos: int = 5) -> Resumen:
    visibles = consulta_visible(usuario).subquery()
    por_estado = dict(
        sesion.execute(select(visibles.c.estado, func.count()).group_by(visibles.c.estado)).all()
    )
    por_metodo = dict(
        sesion.execute(
            select(visibles.c.metodo_sugerido, func.count())
            .where(visibles.c.estado == EstadoAnalisis.completo)
            .group_by(visibles.c.metodo_sugerido)
        ).all()
    )
    ultimos = sesion.scalars(
        consulta_visible(usuario)
        .options(joinedload(Analisis.usuario))
        .order_by(Analisis.creado_en.desc(), Analisis.id.desc())
        .limit(cuantos_ultimos)
    ).all()
    borradores = por_estado.get(EstadoAnalisis.borrador, 0)
    completos = por_estado.get(EstadoAnalisis.completo, 0)
    return Resumen(
        total=borradores + completos,
        borradores=borradores,
        completos=completos,
        por_metodo={metodo: por_metodo.get(metodo, 0) for metodo in range(1, 7)},
        ultimos=list(ultimos),
    )


def _coincide_texto(texto: str):
    patron = f"%{texto.lower()}%"
    operacion = Analisis.entrada["operacion"]
    campos = (
        Analisis.folio,
        operacion["rfc_importador"].as_string(),
        operacion["descripcion_mercancia"].as_string(),
    )
    return or_(*(func.lower(campo).like(patron) for campo in campos))


def _inicio_del_dia(dia: date) -> datetime:
    return datetime.combine(dia, time.min, tzinfo=UTC)


def responder_analisis(
    sesion: Session,
    base: BaseConocimiento,
    analisis: Analisis,
    respuestas: dict[str, Any],
    usuario: Usuario | None = None,
) -> Analisis:
    if analisis.estado == EstadoAnalisis.completo:
        raise AnalisisCompleto(analisis.id)
    _validar_respuestas(base, respuestas)
    anteriores = analisis.entrada["respuestas"]
    acumuladas = dict(anteriores)
    for hecho, valor in respuestas.items():
        if valor is None:
            acumuladas.pop(hecho, None)
        else:
            acumuladas[hecho] = valor
    corrige = any(
        hecho in anteriores and anteriores[hecho] != valor for hecho, valor in respuestas.items()
    )
    if corrige:
        acumuladas = _respuestas_vigentes(base, analisis.entrada["factura"], acumuladas)
    metodo_anterior, valor_anterior = analisis.metodo_sugerido, analisis.valor_aduana_mxn
    _ejecutar(analisis, base, {**analisis.entrada, "respuestas": acumuladas})
    autor = usuario or analisis.usuario
    corregidas = [h for h, v in respuestas.items() if h in anteriores and anteriores[h] != v]
    if corregidas:
        _registrar(analisis, autor, f"Corrigió {_preguntas(len(corregidas))}", MEDIO_PASO_2)
    nuevas = {h: v for h, v in respuestas.items() if h not in anteriores and v is not None}
    if nuevas:
        _registrar_respuestas(analisis, autor, nuevas)
    _registrar_motor(analisis, metodo_anterior, valor_anterior)
    sesion.commit()
    return analisis


def concluir_analisis(sesion: Session, usuario: Usuario, analisis: Analisis) -> Analisis:
    """Guarda la valoración como concluida. Desde ese momento ya no se modifica.

    Solo quien la hizo puede concluirla, y solo si el motor ya no tiene preguntas pendientes.
    """
    if analisis.usuario_id != usuario.id:
        raise NoEsElAutor(analisis.id)
    if analisis.estado == EstadoAnalisis.completo:
        raise AnalisisCompleto(analisis.id)
    if analisis.resultado["estado"] != ESTADO_COMPLETO:
        raise AnalisisSinTerminar(analisis.id)
    analisis.estado = EstadoAnalisis.completo
    _registrar(analisis, usuario, "Guardó la valoración como concluida", MEDIO_ASISTENTE)
    sesion.commit()
    return analisis


MEDIO_ASISTENTE = "Asistente web"
MEDIO_PASO_2 = "Paso 2, Aplicabilidad"
MEDIO_MOTOR = "Motor de reglas"


def _registrar(analisis: Analisis, usuario: Usuario | None, que: str, como: str) -> None:
    analisis.eventos.append(EventoAnalisis(usuario=usuario, que=que, como=como))


def _preguntas(cuantas: int) -> str:
    return "1 respuesta" if cuantas == 1 else f"{cuantas} respuestas"


def _registrar_respuestas(analisis: Analisis, usuario: Usuario, respuestas: dict) -> None:
    cuantas = len(respuestas)
    texto = "Respondió 1 pregunta" if cuantas == 1 else f"Respondió {cuantas} preguntas"
    _registrar(analisis, usuario, texto, MEDIO_PASO_2)


def _registrar_motor(
    analisis: Analisis, metodo_anterior: int | None, valor_anterior: Decimal | None
) -> None:
    """Lo que concluye SEVA, solo cuando cambia: el método sugerido y el valor en aduana."""
    if analisis.metodo_sugerido and analisis.metodo_sugerido != metodo_anterior:
        _registrar(analisis, None, f"Determinó el método {analisis.metodo_sugerido}", MEDIO_MOTOR)
    valor = analisis.valor_aduana_mxn
    if valor is not None and valor != valor_anterior:
        _registrar(analisis, None, f"Calculó el valor en aduana: {valor:,.2f} MXN", MEDIO_MOTOR)


def bitacora(analisis: Analisis) -> list[EventoAnalisis]:
    return list(analisis.eventos)


# Se capturan con los datos de la operación (paso 1), antes de que el motor los pregunte.
HECHOS_DEL_PASO_1 = ("tipo_cambio",)


def _respuestas_vigentes(
    base: BaseConocimiento, factura: dict[str, Any], respuestas: dict[str, Any]
) -> dict[str, Any]:
    """Repite el análisis desde cero con las respuestas dadas y conserva solo las que el motor
    vuelve a preguntar, en el orden en que las pregunta.

    Al corregir una respuesta, las que dependían de la anterior dejan de preguntarse y se
    descartan (por ejemplo, la Capa 2 si el método 1 ya no aplica).
    """
    vigentes: dict[str, Any] = {}
    while True:
        salida = analizar(base, factura | vigentes)
        nuevas = [
            pregunta["hecho"]
            for pregunta in salida["preguntas_pendientes"]
            if pregunta["hecho"] in respuestas and pregunta["hecho"] not in vigentes
        ]
        if not nuevas:
            break
        for hecho in nuevas:
            vigentes[hecho] = respuestas[hecho]
    for hecho in HECHOS_DEL_PASO_1:
        if hecho in respuestas and hecho not in vigentes:
            vigentes[hecho] = respuestas[hecho]
    return vigentes


def _validar_respuestas(base: BaseConocimiento, respuestas: dict[str, Any]) -> None:
    errores = [
        f"'{hecho}' es un dato de la factura, no una respuesta"
        for hecho in respuestas
        if hecho in base.hechos and base.hechos[hecho].fuente == "factura"
    ]
    if errores:
        raise HechosInvalidos(errores)


def _ejecutar(analisis: Analisis, base: BaseConocimiento, entrada: dict[str, Any]) -> None:
    # Si el motor rechaza la entrada, el análisis queda sin cambios.
    salida = analizar(base, entrada["factura"] | entrada["respuestas"])
    valor = salida["valor_aduana"]
    analisis.entrada = entrada
    analisis.resultado = salida
    # Aunque el motor ya no tenga preguntas, la valoración sigue en borrador hasta que el
    # usuario la guarda (concluir_analisis). Así puede revisar y corregir antes.
    analisis.estado = EstadoAnalisis.borrador
    analisis.metodo_sugerido = salida["metodo_sugerido"]
    analisis.valor_aduana_mxn = Decimal(valor["mxn"]) if valor and valor["mxn"] else None
    analisis.version_base = salida["version_base"]
