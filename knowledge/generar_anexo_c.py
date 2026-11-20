"""Genera el Anexo C (Base de conocimiento de SEVA) a partir de base_conocimiento.yaml.

Uso:
    python knowledge/generar_anexo_c.py knowledge/base_conocimiento.yaml docs/anexos/anexo-c.md
"""
import sys
from pathlib import Path

import yaml

OPS = {
    "eq": "=",
    "ne": "≠",
    "in": "∈",
    "gt": ">",
    "vacio": "está vacío",
    "no_vacio": "no está vacío",
    "contiene": "contiene",
    "no_contiene": "no contiene",
    "conocido": "es conocido",
    "desconocido": "aún no se determina",
}

FUENTES = {"factura": "Factura", "usuario": "Usuario", "derivado": "Derivado (motor)"}


def fmt_valor(v):
    if isinstance(v, bool):
        return "verdadero" if v else "falso"
    if isinstance(v, list):
        return "{" + ", ".join(str(x) for x in v) + "}"
    return str(v)


def fmt_condicion(c):
    op = OPS[c["op"]]
    if "valor" in c:
        return f"`{c['hecho']}` {op} {fmt_valor(c['valor'])}"
    return f"`{c['hecho']}` {op}"


def fmt_accion(a):
    t = a["accion"]
    if t == "asignar":
        return f"asignar `{a['hecho']}` = {fmt_valor(a['valor'])}"
    if t == "descartar_metodo":
        return f"descartar método {a['metodo']}"
    if t == "sugerir_metodo":
        return f"sugerir método {a['metodo']}"
    if t == "sumar":
        return "sumar " + " + ".join(f"`{c}`" for c in a["conceptos"])
    if t == "restar":
        return "restar " + " + ".join(f"`{c}`" for c in a["conceptos"])
    if t == "calcular":
        return f"`{a['hecho']}` = `{a['expr']}`"
    if t == "nota":
        return f"nota: {a['texto']}"
    raise ValueError(f"Acción desconocida: {t}")


def esc(s):
    return str(s).replace("|", "\\|").replace("\n", " ")


def generar(kb):
    m = kb["meta"]
    out = []
    out.append("# Anexo C. Base de conocimiento del Sistema Experto de Valoración Aduanera (SEVA)\n")
    out.append(f"**Versión:** {m['version']} · **Fecha:** {m['fecha']} · **Estado:** {m['estado']}\n")
    out.append(
        "Este anexo se genera automáticamente a partir del archivo `base_conocimiento.yaml`, "
        "el mismo que carga el motor de inferencia de SEVA. Por lo tanto, el contenido del anexo "
        "corresponde exactamente a la base de conocimiento implementada.\n"
    )
    out.append("**Fundamento normativo:**\n")
    out += [f"- {f}" for f in m["fundamento"]]
    out.append("")

    out.append("## C.1 Estructura de las reglas\n")
    out.append(
        "Cada regla sigue la forma **SI** (condiciones) → **ENTONCES** (acciones) → **PORQUE** "
        "(fundamento legal). Todas las condiciones de una regla deben cumplirse para que se active. "
        "El motor aplica encadenamiento hacia adelante: evalúa las reglas en orden de prioridad "
        "(mayor primero) y repite el ciclo mientras alguna regla agregue hechos nuevos.\n"
    )
    out.append("Los identificadores siguen el formato `módulo-grupo-número`:\n")
    out += [f"- **{k}**: {v}" for k, v in m["modulos"].items()]
    out.append("")

    out.append("## C.2 Supuestos provisionales\n")
    out.append("| ID | Tema | Decisión |")
    out.append("|---|---|---|")
    for s in kb["supuestos"]:
        out.append(f"| {s['id']} | {esc(s['tema'])} | {esc(s['decision'])} |")
    out.append("")

    out.append("## C.3 Catálogo de hechos\n")
    out.append("| Hecho | Tipo | Valores | Fuente | Capa | Pregunta o descripción |")
    out.append("|---|---|---|---|---|---|")
    for h in kb["hechos"]:
        dominio = fmt_valor(h["dominio"]) if "dominio" in h else "—"
        out.append(
            f"| `{h['id']}` | {h['tipo']} | {esc(dominio)} | {FUENTES[h['fuente']]} | "
            f"{h['capa']} | {esc(h.get('pregunta', '—'))} |"
        )
    out.append("")

    out.append("### C.3.1 Ayuda de las preguntas\n")
    out.append(
        "Explicación que la interfaz muestra en «¿Qué significa esto?». "
        "Borrador pendiente de revisión del experto aduanero.\n"
    )
    out.append("| Hecho | Explicación | Ejemplo | Artículo |")
    out.append("|---|---|---|---|")
    for h in kb["hechos"]:
        if "ayuda" not in h:
            continue
        a = h["ayuda"]
        out.append(
            f"| `{h['id']}` | {esc(a['simple'])} | {esc(a.get('ejemplo') or '—')} | "
            f"{esc(a['articulo'])} |"
        )
    out.append("")

    out.append("## C.4 Reglas\n")
    reglas = kb["reglas"]
    total = len(reglas)
    for i, (mod, titulo) in enumerate(m["modulos"].items(), start=5):
        grupo = [r for r in reglas if r["modulo"] == mod]
        out.append(f"### C.4.{i - 4} {titulo} ({len(grupo)} reglas)\n")
        out.append("| ID | Nombre | SI | ENTONCES | Fundamento |")
        out.append("|---|---|---|---|---|")
        for r in grupo:
            si = "<br>Y ".join(esc(fmt_condicion(c)) for c in r["si"])
            entonces = "<br>".join(esc(fmt_accion(a)) for a in r["entonces"])
            out.append(f"| {r['id']} | {esc(r['nombre'])} | {si} | {entonces} | {esc(r['fundamento'])} |")
        out.append("")

    out.append("## C.5 Explicaciones presentadas al usuario\n")
    out.append("| ID | Explicación |")
    out.append("|---|---|")
    for r in reglas:
        out.append(f"| {r['id']} | {esc(r['explicacion'])} |")
    out.append("")
    out.append(f"**Total de reglas:** {total} · **Total de hechos:** {len(kb['hechos'])}\n")
    return "\n".join(out)


def validar(kb):
    ids_hechos = {h["id"] for h in kb["hechos"]}
    ids_reglas = set()
    errores = []
    for h in kb["hechos"]:
        ayuda = h.get("ayuda")
        if h["fuente"] == "usuario" and not ayuda:
            errores.append(f"{h['id']}: un hecho de usuario requiere ayuda")
        elif ayuda and h["fuente"] != "usuario":
            errores.append(f"{h['id']}: solo los hechos de usuario llevan ayuda")
        elif ayuda and not (
            isinstance(ayuda, dict) and ayuda.get("simple") and ayuda.get("articulo")
        ):
            errores.append(f"{h['id']}: la ayuda requiere simple y articulo")
    for r in kb["reglas"]:
        if r["id"] in ids_reglas:
            errores.append(f"ID de regla duplicado: {r['id']}")
        ids_reglas.add(r["id"])
        for c in r["si"]:
            if c["hecho"] not in ids_hechos:
                errores.append(f"{r['id']}: hecho no catalogado '{c['hecho']}'")
            if c["op"] not in OPS:
                errores.append(f"{r['id']}: operador desconocido '{c['op']}'")
        for a in r["entonces"]:
            for campo in ("hecho",):
                if campo in a and a[campo] not in ids_hechos:
                    errores.append(f"{r['id']}: hecho no catalogado '{a[campo]}'")
            for c in a.get("conceptos", []):
                if c not in ids_hechos:
                    errores.append(f"{r['id']}: concepto no catalogado '{c}'")
    return errores


if __name__ == "__main__":
    src = Path(sys.argv[1] if len(sys.argv) > 1 else "base_conocimiento.yaml")
    dst = Path(sys.argv[2] if len(sys.argv) > 2 else "anexo-c.md")
    kb = yaml.safe_load(src.read_text(encoding="utf-8"))
    errores = validar(kb)
    if errores:
        print("Errores en la base de conocimiento:")
        print("\n".join(f"  - {e}" for e in errores))
        sys.exit(1)
    dst.write_text(generar(kb), encoding="utf-8")
    print(f"Anexo generado: {dst} ({len(kb['reglas'])} reglas, {len(kb['hechos'])} hechos)")
