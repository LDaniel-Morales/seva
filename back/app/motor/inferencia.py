"""Encadenamiento hacia adelante sobre la base de conocimiento.

En cada ciclo se dispara la regla habilitada de mayor prioridad (en empate, la que aparece
primero en el YAML) y se vuelve a empezar, porque sus acciones pueden habilitar reglas
de mayor prioridad. Cada regla se dispara una sola vez por análisis, así que el ciclo
termina a lo más en tantas vueltas como reglas haya.

Una regla está habilitada si todas sus condiciones se cumplen y se conocen los hechos que
necesitan sus acciones (ver acciones.requisitos).
"""

from dataclasses import dataclass
from typing import Any

from app.motor.acciones import Estado, Nota, ejecutar, requisitos
from app.motor.base import BaseConocimiento, Regla
from app.motor.condiciones import evaluar_condiciones
from app.motor.hechos import normalizar_hechos
from app.motor.preguntas import Pregunta, preguntas_pendientes


@dataclass(frozen=True)
class PasoTraza:
    orden: int
    regla: str
    modulo: str
    nombre: str
    explicacion: str
    fundamento: str


@dataclass(frozen=True)
class ResultadoInferencia:
    hechos: dict[str, Any]
    traza: list[PasoTraza]
    notas: list[Nota]
    # Vacía cuando el análisis está completo; si no, lo que falta contestar en la capa actual.
    preguntas: list[Pregunta]
    descartes: dict[int, str]
    version_base: str

    @property
    def completo(self) -> bool:
        return not self.preguntas


def inferir(base: BaseConocimiento, entrada: dict[str, Any]) -> ResultadoInferencia:
    hechos = normalizar_hechos(base, entrada)
    # Las listas derivadas (métodos descartados, incrementables...) empiezan vacías.
    for hecho in base.hechos.values():
        if hecho.fuente == "derivado" and hecho.tipo == "lista":
            hechos[hecho.id] = []
    estado = Estado(hechos=hechos)

    disparadas: set[str] = set()
    traza: list[PasoTraza] = []
    while (regla := _siguiente(base, estado, disparadas)) is not None:
        for accion in regla.entonces:
            ejecutar(accion, estado, regla.id)
        disparadas.add(regla.id)
        traza.append(
            PasoTraza(
                orden=len(traza) + 1,
                regla=regla.id,
                modulo=regla.modulo,
                nombre=regla.nombre,
                explicacion=regla.explicacion,
                fundamento=regla.fundamento,
            )
        )

    return ResultadoInferencia(
        hechos=estado.hechos,
        traza=traza,
        notas=estado.notas,
        preguntas=preguntas_pendientes(base, estado.hechos, disparadas),
        descartes=estado.descartes,
        version_base=base.version,
    )


def _siguiente(base: BaseConocimiento, estado: Estado, disparadas: set[str]) -> Regla | None:
    for regla in base.reglas:
        if regla.id not in disparadas and _habilitada(regla, estado.hechos):
            return regla
    return None


def _habilitada(regla: Regla, hechos: dict[str, Any]) -> bool:
    if evaluar_condiciones(regla.si, hechos).cumple is not True:
        return False
    return all(nombre in hechos for accion in regla.entonces for nombre in requisitos(accion))
