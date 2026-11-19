import copy

import pytest

_BASE_MINIMA = {
    "meta": {"version": "9.9.9", "modulos": {"C1": "Capa 1", "CM": "Cascada", "C2": "Capa 2"}},
    "hechos": [
        {
            "id": "hay_compraventa",
            "tipo": "bool",
            "fuente": "usuario",
            "capa": "C1",
            "pregunta": "¿Hay compraventa?",
            "ayuda": {"simple": "Sin venta no hay precio.", "articulo": "Art. 64 LA"},
        },
        {
            "id": "incoterm",
            "tipo": "enum",
            "dominio": ["EXW", "CIF"],
            "fuente": "factura",
            "capa": "C2",
            "pregunta": "Incoterm",
        },
        {
            "id": "precio_total",
            "tipo": "decimal",
            "fuente": "factura",
            "capa": "C2",
            "pregunta": "Total",
        },
        {
            "id": "flete",
            "tipo": "decimal",
            "fuente": "usuario",
            "capa": "C2",
            "pregunta": "Flete",
            "ayuda": {"simple": "Flete hasta México.", "articulo": "Art. 65 LA"},
        },
        {
            "id": "supuestos",
            "tipo": "lista",
            "fuente": "usuario",
            "capa": "C1",
            "pregunta": "Supuestos",
            "ayuda": {"simple": "Supuestos del art. 68.", "articulo": "Art. 68 LA"},
        },
        {"id": "metodo_1_aplica", "tipo": "bool", "fuente": "derivado", "capa": "C1"},
        {"id": "metodos_descartados", "tipo": "lista", "fuente": "derivado", "capa": "CM"},
        {
            "id": "metodo_sugerido",
            "tipo": "enum",
            "dominio": [1, 2, 3, 4, 5, 6],
            "fuente": "derivado",
            "capa": "CM",
        },
        {"id": "incrementables", "tipo": "lista", "fuente": "derivado", "capa": "C2"},
        {"id": "no_integrables", "tipo": "lista", "fuente": "derivado", "capa": "C2"},
        {
            "id": "valor_aduana_moneda_factura",
            "tipo": "decimal",
            "fuente": "derivado",
            "capa": "C2",
        },
    ],
    "reglas": [
        {
            "id": "R-1",
            "modulo": "C1",
            "nombre": "Sin compraventa",
            "prioridad": 100,
            "si": [{"hecho": "hay_compraventa", "op": "eq", "valor": False}],
            "entonces": [{"accion": "descartar_metodo", "metodo": 1}],
            "fundamento": "Art. 64 LA",
            "explicacion": "No hay compraventa.",
        },
        {
            "id": "R-2",
            "modulo": "C2",
            "nombre": "Precio",
            "prioridad": 30,
            "si": [{"hecho": "metodo_1_aplica", "op": "eq", "valor": True}],
            "entonces": [
                {
                    "accion": "calcular",
                    "hecho": "valor_aduana_moneda_factura",
                    "expr": "precio_total",
                }
            ],
            "fundamento": "Art. 64 LA",
            "explicacion": "Base del valor.",
        },
    ],
}


@pytest.fixture
def base_minima() -> dict:
    """Base válida y pequeña; cada prueba la altera para provocar un error concreto."""
    return copy.deepcopy(_BASE_MINIMA)
