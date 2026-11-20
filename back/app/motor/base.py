"""Carga de knowledge/base_conocimiento.yaml y validación contra el catálogo de hechos.

Si la base tiene errores se lanza BaseConocimientoInvalida con todos ellos a la vez,
para corregirlos en una sola pasada.
"""

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml

from app.motor import expresiones

TIPOS = {"bool", "enum", "decimal", "fecha", "lista"}
FUENTES = {"factura", "usuario", "derivado"}
METODOS = {1, 2, 3, 4, 5, 6}

# Operadores que comparan contra `valor` y los que solo miran el hecho.
OPERADORES_CON_VALOR = {"eq", "ne", "in", "gt", "contiene", "no_contiene"}
OPERADORES_SIN_VALOR = {"vacio", "no_vacio", "conocido", "desconocido"}
OPERADORES = OPERADORES_CON_VALOR | OPERADORES_SIN_VALOR

ACCIONES = {"asignar", "descartar_metodo", "sugerir_metodo", "sumar", "restar", "calcular", "nota"}

# Hechos derivados que las acciones modifican directamente; deben existir en el catálogo.
HECHO_DESCARTADOS = "metodos_descartados"
HECHO_METODO = "metodo_sugerido"
HECHO_INCREMENTABLES = "incrementables"
HECHO_NO_INTEGRABLES = "no_integrables"
HECHO_VALOR = "valor_aduana_moneda_factura"
HECHOS_DEL_MOTOR = (
    HECHO_DESCARTADOS,
    HECHO_METODO,
    HECHO_INCREMENTABLES,
    HECHO_NO_INTEGRABLES,
    HECHO_VALOR,
)


class BaseConocimientoInvalida(Exception):
    def __init__(self, errores: list[str]):
        self.errores = errores
        detalle = "\n".join(f"  - {error}" for error in errores)
        super().__init__(f"La base de conocimiento tiene {len(errores)} error(es):\n{detalle}")


CAMPOS_AYUDA = {"simple", "ejemplo", "articulo"}


@dataclass(frozen=True)
class Ayuda:
    """Explicación de una pregunta para quien no conoce la ley de memoria."""

    simple: str
    articulo: str
    ejemplo: str | None = None


@dataclass(frozen=True)
class Hecho:
    id: str
    tipo: str
    fuente: str
    capa: str
    pregunta: str | None = None
    dominio: tuple | None = None
    ayuda: Ayuda | None = None


@dataclass(frozen=True)
class Condicion:
    hecho: str
    op: str
    valor: Any = None


@dataclass(frozen=True)
class Regla:
    id: str
    modulo: str
    nombre: str
    prioridad: int
    si: tuple[Condicion, ...]
    entonces: tuple[dict, ...]
    fundamento: str
    explicacion: str


@dataclass(frozen=True)
class BaseConocimiento:
    version: str
    hechos: dict[str, Hecho]
    # Ordenadas por prioridad descendente; con la misma prioridad conservan el orden del YAML.
    reglas: tuple[Regla, ...]
    supuestos: tuple[dict, ...] = field(default_factory=tuple)
    fecha: str | None = None
    estado: str | None = None


def cargar_base(ruta: Path) -> BaseConocimiento:
    try:
        datos = yaml.safe_load(Path(ruta).read_text(encoding="utf-8"))
    except FileNotFoundError as error:
        raise BaseConocimientoInvalida([f"no existe el archivo {ruta}"]) from error
    except yaml.YAMLError as error:
        raise BaseConocimientoInvalida([f"YAML mal formado: {error}"]) from error
    return construir_base(datos)


def construir_base(datos: Any) -> BaseConocimiento:
    errores: list[str] = []
    if not isinstance(datos, dict):
        raise BaseConocimientoInvalida(["la raíz del YAML debe ser un mapa"])

    meta = datos.get("meta") or {}
    version = meta.get("version")
    if not version:
        errores.append("meta.version es obligatorio")
    modulos = set((meta.get("modulos") or {}).keys())
    if not modulos:
        errores.append("meta.modulos debe declarar al menos un módulo")

    hechos = _construir_hechos(datos.get("hechos") or [], modulos, errores)
    reglas = _construir_reglas(datos.get("reglas") or [], modulos, hechos, errores)

    if errores:
        raise BaseConocimientoInvalida(errores)

    ordenadas = sorted(reglas, key=lambda regla: -regla.prioridad)
    return BaseConocimiento(
        version=str(version),
        hechos=hechos,
        reglas=tuple(ordenadas),
        supuestos=tuple(datos.get("supuestos") or ()),
        fecha=meta.get("fecha"),
        estado=meta.get("estado"),
    )


def _construir_ayuda(crudo: dict, fuente: str, donde: str, errores: list[str]) -> Ayuda | None:
    """Todo hecho que pregunta el usuario lleva ayuda con explicación y artículo."""
    ayuda = crudo.get("ayuda")
    if ayuda is None:
        if fuente == "usuario":
            errores.append(f"{donde}: un hecho de usuario requiere ayuda")
        return None
    if fuente != "usuario":
        errores.append(f"{donde}: solo los hechos de usuario llevan ayuda")
        return None
    if not isinstance(ayuda, dict):
        errores.append(f"{donde}: la ayuda debe tener simple, articulo y, opcional, ejemplo")
        return None
    sobrantes = set(ayuda) - CAMPOS_AYUDA
    if sobrantes:
        errores.append(f"{donde}: campos de ayuda desconocidos {sorted(sobrantes)}")
    faltantes = [campo for campo in ("simple", "articulo") if not ayuda.get(campo)]
    if faltantes:
        errores.append(f"{donde}: la ayuda requiere {', '.join(faltantes)}")
        return None
    return Ayuda(simple=ayuda["simple"], articulo=ayuda["articulo"], ejemplo=ayuda.get("ejemplo"))


def _construir_hechos(crudos: list, modulos: set[str], errores: list[str]) -> dict[str, Hecho]:
    hechos: dict[str, Hecho] = {}
    if not crudos:
        errores.append("el catálogo de hechos está vacío")
    for crudo in crudos:
        id_ = crudo.get("id")
        donde = f"hecho '{id_}'"
        if not id_:
            errores.append("hay un hecho sin id")
            continue
        if id_ in hechos:
            errores.append(f"{donde} está duplicado")
            continue
        tipo, fuente, capa = crudo.get("tipo"), crudo.get("fuente"), crudo.get("capa")
        if tipo not in TIPOS:
            errores.append(f"{donde}: tipo '{tipo}' no válido")
        if fuente not in FUENTES:
            errores.append(f"{donde}: fuente '{fuente}' no válida")
        if capa not in modulos:
            errores.append(f"{donde}: capa '{capa}' no está en meta.modulos")
        if tipo == "enum" and not crudo.get("dominio"):
            errores.append(f"{donde}: un enum requiere dominio")
        if fuente in {"factura", "usuario"} and not crudo.get("pregunta"):
            errores.append(f"{donde}: un hecho de entrada requiere pregunta")
        dominio = crudo.get("dominio")
        hechos[id_] = Hecho(
            id=id_,
            tipo=tipo,
            fuente=fuente,
            capa=capa,
            pregunta=crudo.get("pregunta"),
            dominio=tuple(dominio) if dominio else None,
            ayuda=_construir_ayuda(crudo, fuente, donde, errores),
        )

    for id_ in HECHOS_DEL_MOTOR:
        if id_ in hechos and hechos[id_].fuente != "derivado":
            errores.append(f"hecho '{id_}': el motor lo modifica, debe ser derivado")
        elif id_ not in hechos:
            errores.append(f"hecho '{id_}': el motor lo requiere y no está en el catálogo")
    return hechos


def _construir_reglas(
    crudas: list, modulos: set[str], hechos: dict[str, Hecho], errores: list[str]
) -> list[Regla]:
    reglas: list[Regla] = []
    ids: set[str] = set()
    if not crudas:
        errores.append("la base no tiene reglas")
    for cruda in crudas:
        id_ = cruda.get("id")
        donde = f"regla '{id_}'"
        if not id_:
            errores.append("hay una regla sin id")
            continue
        if id_ in ids:
            errores.append(f"{donde} está duplicada")
        ids.add(id_)

        if cruda.get("modulo") not in modulos:
            errores.append(f"{donde}: módulo '{cruda.get('modulo')}' no está en meta.modulos")
        prioridad = cruda.get("prioridad")
        if not isinstance(prioridad, int) or isinstance(prioridad, bool):
            errores.append(f"{donde}: la prioridad debe ser un entero")
            prioridad = 0
        for campo in ("nombre", "fundamento", "explicacion"):
            if not cruda.get(campo):
                errores.append(f"{donde}: falta '{campo}'")

        si = cruda.get("si") or []
        if not si:
            errores.append(f"{donde}: debe tener al menos una condición en 'si'")
        condiciones = tuple(_validar_condicion(c, donde, hechos, errores) for c in si)

        entonces = cruda.get("entonces") or []
        if not entonces:
            errores.append(f"{donde}: debe tener al menos una acción en 'entonces'")
        for accion in entonces:
            _validar_accion(accion, donde, hechos, errores)

        reglas.append(
            Regla(
                id=id_,
                modulo=cruda.get("modulo"),
                nombre=cruda.get("nombre", ""),
                prioridad=prioridad,
                si=condiciones,
                entonces=tuple(entonces),
                fundamento=cruda.get("fundamento", ""),
                explicacion=cruda.get("explicacion", ""),
            )
        )
    return reglas


def _validar_condicion(
    cruda: dict, donde: str, hechos: dict[str, Hecho], errores: list[str]
) -> Condicion:
    id_hecho, op = cruda.get("hecho"), cruda.get("op")
    condicion = Condicion(hecho=id_hecho, op=op, valor=cruda.get("valor"))
    hecho = hechos.get(id_hecho)
    if hecho is None:
        errores.append(
            f"{donde}: la condición usa el hecho '{id_hecho}', que no está en el catálogo"
        )
    if op not in OPERADORES:
        errores.append(f"{donde}: operador '{op}' no válido")
        return condicion
    if op in OPERADORES_CON_VALOR and "valor" not in cruda:
        errores.append(f"{donde}: el operador '{op}' requiere 'valor'")
    if op in OPERADORES_SIN_VALOR and "valor" in cruda:
        errores.append(f"{donde}: el operador '{op}' no lleva 'valor'")
    if op == "in" and not isinstance(cruda.get("valor"), list):
        errores.append(f"{donde}: el operador 'in' requiere una lista en 'valor'")
    if op in {"vacio", "no_vacio", "contiene", "no_contiene"} and hecho and hecho.tipo != "lista":
        errores.append(f"{donde}: '{op}' solo aplica a hechos de tipo lista ('{id_hecho}')")
    if op == "gt" and hecho and hecho.tipo != "decimal":
        errores.append(f"{donde}: 'gt' solo aplica a hechos decimales ('{id_hecho}')")
    if hecho and hecho.dominio and op in {"eq", "ne", "in"}:
        valores = cruda.get("valor") if op == "in" else [cruda.get("valor")]
        for valor in valores or []:
            if valor not in hecho.dominio:
                errores.append(f"{donde}: '{valor}' no está en el dominio de '{id_hecho}'")
    return condicion


def _validar_accion(accion: dict, donde: str, hechos: dict[str, Hecho], errores: list[str]):
    tipo = accion.get("accion")
    if tipo not in ACCIONES:
        errores.append(f"{donde}: acción '{tipo}' no válida")
        return

    if tipo in {"asignar", "calcular"}:
        destino = hechos.get(accion.get("hecho"))
        if destino is None:
            errores.append(f"{donde}: '{tipo}' usa el hecho '{accion.get('hecho')}', que no existe")
        elif destino.fuente != "derivado":
            errores.append(f"{donde}: '{tipo}' solo puede modificar hechos derivados")
        if tipo == "asignar" and "valor" not in accion:
            errores.append(f"{donde}: 'asignar' requiere 'valor'")
        valor = accion.get("valor")
        if tipo == "asignar" and destino and destino.dominio and valor not in destino.dominio:
            errores.append(f"{donde}: '{valor}' no está en el dominio de '{destino.id}'")
        if tipo == "calcular":
            _validar_expresion(accion.get("expr"), donde, hechos, errores)

    elif tipo in {"descartar_metodo", "sugerir_metodo"}:
        if accion.get("metodo") not in METODOS:
            errores.append(f"{donde}: '{tipo}' requiere un método del 1 al 6")

    elif tipo in {"sumar", "restar"}:
        conceptos = accion.get("conceptos")
        if not isinstance(conceptos, list) or not conceptos:
            errores.append(f"{donde}: '{tipo}' requiere una lista de conceptos")
            return
        for concepto in conceptos:
            hecho = hechos.get(concepto)
            if hecho is None:
                errores.append(f"{donde}: el concepto '{concepto}' no está en el catálogo")
            elif hecho.tipo != "decimal":
                errores.append(f"{donde}: el concepto '{concepto}' debe ser decimal")

    elif tipo == "nota" and not accion.get("texto"):
        errores.append(f"{donde}: 'nota' requiere 'texto'")


def _validar_expresion(expr: Any, donde: str, hechos: dict[str, Hecho], errores: list[str]):
    if not isinstance(expr, str) or not expr.strip():
        errores.append(f"{donde}: 'calcular' requiere 'expr'")
        return
    try:
        usados = expresiones.nombres(expr)
    except expresiones.ExpresionInvalida as error:
        errores.append(f"{donde}: {error}")
        return
    for nombre in sorted(usados):
        hecho = hechos.get(nombre)
        if hecho is None:
            errores.append(f"{donde}: la expresión usa '{nombre}', que no está en el catálogo")
        elif hecho.tipo != "decimal":
            errores.append(f"{donde}: la expresión usa '{nombre}', que no es decimal")
