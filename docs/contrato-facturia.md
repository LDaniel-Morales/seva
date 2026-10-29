# Contrato de datos SEVA ↔ FacturIA

**Versión del contrato:** `1.0` · **Esquema:** `back/app/schemas/analisis.py` (`AnalisisCrear` y `Factura`)

FacturIA extrae los datos de una factura comercial y los entrega a SEVA en este JSON. La interfaz de SEVA captura los mismos campos a mano, así que el análisis funciona aunque FacturIA no esté disponible.

## Petición

`POST /analisis` con un token de sesión (`Authorization: Bearer <token>`).

```json
{
  "version_contrato": "1.0",
  "factura": {
    "precio_total": "4821.00",
    "moneda": "EUR",
    "fecha_factura": "2026-10-01",
    "incoterm": "EXW",
    "partidas": [
      { "descripcion": "Mercancía según factura", "cantidad": "1", "precio_unitario": "4721.00", "importe": "4721.00", "origen": "IT" },
      { "descripcion": "Embalaje: caja de madera", "importe": "100.00" }
    ],
    "embalaje_en_factura": "100.00",
    "origen_preferencial_declarado": true
  },
  "respuestas": {}
}
```

## Campos de `factura`

Son los hechos con `fuente: factura` del catálogo de `knowledge/base_conocimiento.yaml`.

| Campo | Tipo | Obligatorio | Descripción |
|---|---|---|---|
| `precio_total` | monto | Sí | Total de la factura en su moneda; mayor que 0 |
| `moneda` | texto | Sí | `MXN`, `USD`, `EUR` u `otra` |
| `incoterm` | texto | Sí | `EXW`, `FCA`, `FAS`, `FOB`, `CFR`, `CPT`, `CIF`, `CIP`, `DAP`, `DPU` o `DDP` |
| `fecha_factura` | fecha | No | `AAAA-MM-DD` |
| `partidas` | lista | No | Cada partida: `descripcion` (obligatoria), `cantidad`, `precio_unitario`, `importe` y `origen` |
| `embalaje_en_factura` | monto | No | Embalaje que ya viene facturado como partida; `"0"` si no hay |
| `origen_preferencial_declarado` | booleano | No | Si la factura incluye una declaración de origen preferencial |

Si un campo opcional no se envía, SEVA lo pregunta al usuario cuando lo necesite; nunca supone un valor.

## Reglas

- **Montos como texto:** `"4821.00"`, nunca `4821.0`. Un número decimal de JSON se rechaza porque ya perdió precisión. También se aceptan enteros (`100`).
- **Campos desconocidos:** se rechazan. Un campo nuevo exige una nueva versión del contrato.
- **`respuestas`:** son las respuestas del usuario (hechos con `fuente: usuario`). FacturIA envía `{}`; la interfaz las completa paso a paso con `PATCH /analisis/{id}`.
- **Errores:** una petición inválida responde `422` con el detalle del campo.

## Versionado

| Versión | Cambios |
|---|---|
| `1.0` | Versión inicial |

Un cambio que agregue, quite o redefina un campo incrementa la versión. SEVA rechaza versiones que no conoce.
