# Casos de prueba

Facturas simuladas y casos de verificación del motor de inferencia. Cada caso es un archivo JSON con datos **anonimizados**: no se suben facturas reales.

## Formato

```json
{
  "id": "ejemplo-f0-sin-compraventa",
  "descripcion": "No hay compraventa: se descarta el método 1 y se activa la cascada",
  "fuente": "simulado",
  "entrada": {
    "factura": {
      "precio_total": "1000.00",
      "moneda": "USD",
      "fecha_factura": "2026-10-01",
      "incoterm": "FOB",
      "partidas": [],
      "embalaje_en_factura": "0.00",
      "origen_preferencial_declarado": false
    },
    "respuestas": {
      "hay_compraventa": false
    }
  },
  "esperado": {
    "metodo_1_aplica": false,
    "cascada_activa": true,
    "metodos_descartados_incluyen": [1]
  }
}
```

## Reglas

- `entrada.factura` solo lleva hechos con `fuente: factura` del catálogo de `knowledge/base_conocimiento.yaml`.
- `entrada.respuestas` solo lleva hechos con `fuente: usuario`.
- Los montos y el tipo de cambio se escriben como **texto** (`"4821.00"`) para leerlos como `Decimal` sin pérdida de precisión.
- En `esperado` solo se incluyen los campos que el caso quiere verificar.
- `fuente` indica de dónde sale el caso: `experto`, `simulado` o `documento`.
- Nombre del archivo: el mismo `id` del caso, en minúsculas y con guiones (`air-power-italcer.json`).
