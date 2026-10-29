# Árbol de decisión de SEVA
### Sistema Experto de Valoración Aduanera — Base de conocimiento v0.1

> **Estado:** borrador para revisión con el experto aduanero.
> **Fundamento:** Ley Aduanera (arts. 64 a 78) y Acuerdo relativo a la Aplicación del Artículo VII del GATT (Acuerdo de Valoración de la OMC).
> Los puntos marcados con 🔎 deben confirmarse con el experto antes de codificarse.

---

## 1. La idea en una página

**¿Qué es el valor en aduana?** Es la cantidad, en pesos, sobre la que se calculan los impuestos de una importación: el IGI, el IVA y, en su caso, las cuotas compensatorias. Si el valor está mal, todos los impuestos también.

**¿Por qué hay varios métodos?** Porque no siempre se puede confiar en el precio de la factura. La ley establece **seis métodos en orden estricto** (art. 71). Solo se pasa al siguiente cuando el anterior no se puede aplicar.

Una analogía útil es **tasar un auto usado**:

| Paso | En la vida diaria | En aduanas |
|---|---|---|
| 1 | Uso el precio que pagué, si fue una compra normal | **Valor de transacción**: el precio de la factura |
| 2 | Si no es confiable, veo cuánto pagaron otros por el mismo modelo, mismo año | **Mercancías idénticas** |
| 3 | Si no hay, busco un modelo equivalente de otra marca | **Mercancías similares** |
| 4 | Si tampoco, parto del precio de reventa en el lote y le resto la ganancia del vendedor | **Método deductivo** |
| 5 | Si no, sumo cuánto costó fabricarlo, más gastos y utilidad | **Método reconstruido** |
| 6 | Si nada funciona, hago una estimación razonable con reglas claras | **Último recurso** |

**SEVA trabaja en dos capas:**

- **Capa 1 — ¿Qué método aplica?** Son preguntas que la factura casi nunca responde: si las partes están vinculadas, si hay restricciones, etc. Las contesta el usuario.
- **Capa 2 — ¿Cuánto vale?** Con los datos de la factura (que en el futuro llenará FacturIA), se calcula el valor y sus ajustes.

```mermaid
flowchart TD
    A[Factura + respuestas del usuario] --> B{Capa 1<br/>¿Aplica el método 1?}
    B -- Sí --> C[Capa 2<br/>Cálculo del valor de transacción]
    B -- No --> D{Métodos 2 a 6<br/>en orden}
    C --> E[Valor en aduana en MXN<br/>+ explicación con artículos]
    D --> F[Método sugerido<br/>+ explicación con artículos]
```

---

## 2. Capa 1 — ¿Se puede usar el precio de la factura?

El método 1 es la regla general. Para usarlo hay que pasar **cinco filtros**. Si cualquiera falla, el precio de la factura **no es confiable** y se pasa al método 2.

```mermaid
flowchart TD
    N0{F0. ¿Hay una compraventa<br/>para exportación a México?}
    N0 -- No --> X[Descartar método 1]
    N0 -- Sí --> N1{F1. ¿Hay restricciones<br/>al uso o reventa?}
    N1 -- Sí, de las no permitidas --> X
    N1 -- No / permitidas --> N2{F2. ¿El precio depende de una<br/>condición que no se puede valorar?}
    N2 -- Sí --> X
    N2 -- No --> N3{F3. ¿Parte de la reventa<br/>regresa al vendedor?}
    N3 -- Sí, y no se puede cuantificar --> X
    N3 -- No / sí se cuantifica --> N4{F4. ¿Comprador y vendedor<br/>están vinculados?}
    N4 -- No --> OK[✅ Método 1 aplica → Capa 2]
    N4 -- Sí --> N5{F5. ¿La vinculación<br/>influyó en el precio?}
    N5 -- No --> OK
    N5 -- Sí --> X
    X --> M2[Ir a la cascada de métodos 2–6]
```

### F0. ¿Existe una compraventa para exportación? — *Art. 64*

**En palabras simples:** el método 1 parte de un precio. Si no hubo venta, no hay precio que usar.

| Situación | ¿Hay compraventa? |
|---|---|
| Factura comercial normal entre comprador y vendedor | ✅ Sí |
| Donación, muestra gratuita, mercancía en garantía sin cargo | ❌ No |
| Envío en consignación (se paga solo si se vende) | ❌ No |
| Arrendamiento o préstamo | ❌ No |
| Envío entre sucursales de la misma empresa | ❌ No |

**Pregunta al usuario:** *¿La mercancía fue comprada por el importador, con un precio pagado o por pagar?*

### F1. ¿Hay restricciones a la mercancía? — *Art. 67, fr. I*

**En palabras simples:** si el vendedor te impone condiciones sobre lo que puedes hacer con la mercancía, el precio refleja esas condiciones y no el valor real.

Hay **tres restricciones que sí se permiten** y no afectan:
1. Las que impone la ley o la autoridad mexicana (por ejemplo, una NOM).
2. Las que solo limitan **en qué zona** se puede revender.
3. Las que **no afectan sustancialmente** el valor.

**Preguntas al usuario:**
- *¿El vendedor limita el uso o la reventa de la mercancía?*
- *Si sí, ¿la restricción es de alguno de los tres tipos permitidos?*

### F2. ¿El precio depende de una condición? — *Art. 67, fr. II*

**En palabras simples:** "te lo vendo a este precio **si** también me compras otra cosa". Si esa condición no se puede traducir a dinero, no se sabe cuánto vale realmente la mercancía.

**Pregunta al usuario:** *¿El precio está sujeto a alguna condición o contraprestación adicional? ¿Se puede determinar su valor en dinero?*

### F3. ¿Hay reversión al vendedor? — *Art. 67, fr. III*

**En palabras simples:** "cuando revendas esto en México, me das el 10 % de lo que ganes". Ese 10 % también es parte del precio.

- Si **se puede calcular**, el método 1 sigue siendo válido y el monto se **suma** como incrementable (art. 65, fr. IV).
- Si **no se puede calcular**, se descarta el método 1.

**Pregunta al usuario:** *¿Parte de lo que se obtenga por la reventa o el uso de la mercancía regresa al vendedor? ¿Se conoce el monto?*

### F4. ¿Comprador y vendedor están vinculados? — *Art. 68*

**En palabras simples:** si las dos empresas "son de la misma familia", el precio podría no ser de mercado. La ley define ocho supuestos de vinculación:

1. Una persona ocupa cargos de dirección en la empresa de la otra.
2. Están legalmente reconocidas como socios de negocios.
3. Hay relación patrón–trabajador.
4. Una persona posee el 5 % o más de las acciones con voto de ambas.
5. Una controla a la otra, directa o indirectamente.
6. Ambas son controladas por un tercero.
7. Juntas controlan a un tercero.
8. Son de la misma familia.

**Pregunta al usuario:** *¿Se cumple alguno de estos supuestos entre comprador y vendedor?* (casillas de selección)

### F5. ¿La vinculación influyó en el precio? — *Art. 67, fr. IV*

**En palabras simples:** estar vinculados **no descalifica automáticamente** el precio. Solo importa si la relación lo alteró.

Se puede demostrar que no influyó cuando:
- El precio se fijó igual que con clientes no vinculados.
- El precio se parece a un **valor criterio**: valores aceptados antes para mercancías idénticas o similares, o valores deductivos o reconstruidos.

**Pregunta al usuario:** *¿Puede demostrarse que el precio es equivalente al que se pactaría con un comprador no vinculado?*

🔎 **Para el experto:** ¿qué evidencia se acepta en la práctica? ¿Basta la declaración del importador en la manifestación de valor?

---

## 3. La cascada — Métodos 2 a 6 — *Art. 71*

Si el método 1 se descartó, SEVA prueba los métodos en orden. En cada uno hace **una pregunta clave**: ¿existe la información necesaria?

```mermaid
flowchart TD
    M2{M2. ¿Hay importaciones de mercancías<br/>IDÉNTICAS con valor aceptado?}
    M2 -- Sí --> R2[✅ Método 2 — Art. 72]
    M2 -- No --> M3{M3. ¿Hay importaciones de mercancías<br/>SIMILARES con valor aceptado?}
    M3 -- Sí --> R3[✅ Método 3 — Art. 73]
    M3 -- No --> INV{¿El importador pidió<br/>invertir el orden 4 ↔ 5?}
    INV -- No --> M4{M4. ¿Se revende en México<br/>y se conoce el precio?}
    INV -- Sí --> M5b{M5. ¿El productor da<br/>sus costos?}
    M4 -- Sí --> R4[✅ Método 4 — Art. 74]
    M4 -- No --> M5{M5. ¿El productor da<br/>sus costos?}
    M5 -- Sí --> R5[✅ Método 5 — Art. 77]
    M5 -- No --> R6[✅ Método 6 — Art. 78]
    M5b -- Sí --> R5
    M5b -- No --> M4b{M4. ¿Se revende en México<br/>y se conoce el precio?}
    M4b -- Sí --> R4
    M4b -- No --> R6
```

### Método 2 — Mercancías idénticas — *Art. 72*

**En palabras simples:** "Alguien más importó **exactamente lo mismo** hace poco y la aduana aceptó su precio. Uso ese precio."

**Idénticas** significa iguales en todo: características físicas, calidad y prestigio comercial. Pequeñas diferencias de apariencia no importan.

**Condiciones:**
- Producidas en el **mismo país**.
- Exportadas a México en el **mismo momento o uno aproximado**.
- Su valor de transacción **ya fue aceptado** por la aduana.
- Se prefieren las del mismo productor; si hay varias, se usa el **valor más bajo**.

**Pregunta al usuario:** *¿Tiene registro de importaciones de mercancías idénticas, del mismo país de producción, en fechas cercanas y con valor aceptado?*

### Método 3 — Mercancías similares — *Art. 73*

**En palabras simples:** "No hay idénticas, pero hay algo **equivalente**: otra marca, misma función."

**Similares** significa que, sin ser iguales, tienen composición y características parecidas, cumplen **las mismas funciones** y son **comercialmente intercambiables**. Se consideran la calidad, el prestigio y la marca.

Las demás condiciones son iguales a las del método 2.

**Pregunta al usuario:** *¿Tiene registro de importaciones de mercancías similares (mismas funciones, intercambiables) con valor aceptado?*

### Método 4 — Deductivo — *Arts. 74 y 75*

**En palabras simples:** "Empiezo por **el precio al que se vende en México** y voy restando hacia atrás hasta llegar al valor en frontera."

**Se resta del precio de reventa:**
- Comisiones, o utilidades y gastos generales.
- Fletes y seguros **dentro de México**.
- Impuestos y contribuciones pagados en México por la importación.

**Condiciones:**
- Venta en México en el **mismo estado** en que se importó.
- A compradores **no vinculados**.
- En el momento de la importación o dentro de los **90 días** siguientes.

**Pregunta al usuario:** *¿La mercancía (o una idéntica o similar) se revende en México a compradores no vinculados, en el mismo estado, dentro de 90 días? ¿Se conoce ese precio?*

### Método 5 — Reconstruido — *Art. 77*

**En palabras simples:** "Armo el valor **como receta**: materiales + fabricación + gastos + utilidad normal del productor + transporte."

Exige información de costos del **productor extranjero**, que pocas veces la comparte. Por eso es un método poco común en la práctica.

**Pregunta al usuario:** *¿El productor extranjero puede proporcionar información verificable sobre sus costos de producción?*

> **Inversión del orden:** a petición del importador, el método 5 puede aplicarse antes que el 4 (art. 71). SEVA debe preguntarlo antes de entrar a esta parte de la cascada.

### Método 6 — Último recurso — *Art. 78*

**En palabras simples:** "Ninguno funcionó tal cual. Aplico los métodos anteriores **con flexibilidad razonable**, pero hay cosas que **están prohibidas**."

**No se puede usar como base:**
- El precio de venta en México de mercancías **fabricadas en México**.
- Un sistema que elija **el más alto** de dos valores posibles.
- El precio en el **mercado interno del país exportador**.
- Costos de producción distintos de los del método reconstruido.
- El precio de exportación a **un tercer país**.
- Valores **mínimos** o arbitrarios.

**Salida de SEVA:** sugiere el método 6 y lista estas prohibiciones como recordatorio. No calcula el valor.

---

## 4. Capa 2 — Cálculo del valor de transacción

Solo se ejecuta si la Capa 1 concluyó **método 1**.

### La fórmula

```
Valor en aduana = Precio pagado
                + Incrementables (art. 65)       ← lo que falta en la factura
                − No integrables (art. 66)       ← lo que sobra en la factura
                × Tipo de cambio                 ← convertir a pesos
```

### 4.1 Precio pagado o por pagar — *Art. 64*

Es **todo** lo que el comprador paga al vendedor como condición de la venta, aunque sea indirecto (por ejemplo, pagar una deuda del vendedor).

### 4.2 Incrementables: lo que hay que **sumar** — *Art. 65*

**En palabras simples:** si algo forma parte de lo que cuesta poner la mercancía en la frontera mexicana, pero **no viene en la factura**, se suma.

| # | Concepto | Ejemplo | ¿De dónde sale el dato? |
|---|---|---|---|
| I-a | Comisiones y corretaje (**excepto** comisiones de compra) | Comisión a un agente del vendedor | Usuario |
| I-b | Envases que forman un todo con la mercancía | Estuche de un instrumento | Factura / Usuario |
| I-c | Embalaje (materiales y mano de obra) | Caja de madera, tarima | Factura / Usuario |
| I-d | **Flete, seguro y gastos conexos hasta México** | Transporte, maniobras de carga | **Depende del Incoterm** |
| II | Bienes y servicios que el comprador aportó gratis o barato (*assists*) | Moldes, herramientas, diseño hecho fuera de México | Usuario |
| III | Regalías y licencias pagadas como condición de venta | Pago por uso de una marca | Usuario |
| IV | Reversiones cuantificables (ver F3) | % de la reventa | Usuario |

#### El Incoterm decide el flete y el seguro

Este es el punto más práctico de la Capa 2. El Incoterm dice **hasta dónde** el vendedor ya pagó el transporte:

| Incoterm | El precio ya incluye… | Hay que sumar |
|---|---|---|
| **EXW** | Nada; la mercancía se recoge en la bodega del vendedor | Carga, flete interno de origen, flete internacional, seguro, maniobras hasta México |
| FCA | Entrega al transportista en origen | Flete internacional, seguro |
| FOB | Mercancía a bordo del buque en origen | Flete internacional, seguro |
| CFR | Flete hasta el puerto de destino | Seguro |
| CIF / CIP | Flete y seguro hasta destino | Normalmente nada |
| DAP / DPU / DDP | Entrega en México | Revisar si incluye conceptos que **no** deben integrarse (art. 66) |

🔎 **Para el experto:** confirmar el punto exacto hasta el que se suman los gastos (art. 56, fr. I) y cómo se trata el flete en DAP/DDP en la práctica.

### 4.3 No integrables: lo que hay que **restar** — *Art. 66*

**En palabras simples:** si la factura incluye cosas que ocurren **después** de que la mercancía llega a México, no forman parte del valor. Solo se restan si vienen **desglosadas** del precio.

- Instalación, armado, montaje, mantenimiento o asistencia técnica **después** de importar.
- Transporte y seguro **dentro de México**.
- Impuestos y contribuciones mexicanos.

🔎 **Para el experto:** confirmar el tratamiento de los **intereses por financiamiento** (pagos diferidos) y su fundamento exacto.

### 4.4 Conversión a pesos

Si la factura está en moneda extranjera, se convierte con el **tipo de cambio aplicable** publicado en el DOF (arts. 20 del CFF y 56 de la Ley Aduanera). Para monedas distintas al dólar, se usa la equivalencia que publica Banxico.

🔎 **Para el experto:** confirmar qué fecha de tipo de cambio aplica en la operación típica que él maneja.

---

## 5. Caso de prueba: factura Air Power → Italcer

Esta es la factura que marcó el experto. Recorrido en SEVA:

| Paso | Dato | Resultado |
|---|---|---|
| F0 | Factura comercial, compraventa con pago a 90 días | ✅ Hay compraventa |
| F1–F3 | No hay información en la factura | ❓ Preguntar al usuario |
| F4–F5 | No hay información en la factura | ❓ Preguntar al usuario |
| Precio | Total factura: **4,821.00 EUR** | Base |
| Embalaje | Ya viene como partida (caja de madera, 100.00 EUR) | ✅ Ya incluido; **no sumar otra vez** |
| Incoterm | **EXW** Sassuolo, Italia | ⚠️ Sumar carga, flete Sassuolo → puerto, flete marítimo, seguro y maniobras hasta México |
| Pago | 90 días, sin intereses desglosados | Nada que restar |
| Moneda | EUR | Convertir a MXN |
| Origen | "European Union origin", declaración de origen preferencial | ℹ️ **No afecta el valor.** Sirve para la tasa preferencial del IGI (TLCUEM). Se reporta como nota |

**Si las respuestas F1–F5 son todas favorables:**

```
Valor en aduana (EUR) = 4,821.00 + flete_origen + flete_internacional + seguro + maniobras
Valor en aduana (MXN) = Valor en aduana (EUR) × tipo_de_cambio_EUR_MXN
```

---

## 6. Catálogo de hechos (base del contrato JSON)

Estos son los **hechos** que el motor recibe. La columna "Fuente" define qué llena FacturIA y qué pregunta la interfaz.

| Hecho | Tipo | Fuente | Usado en |
|---|---|---|---|
| `hay_compraventa` | bool | Usuario (FacturIA puede sugerir) | F0 |
| `restriccion_existe` | bool | Usuario | F1 |
| `restriccion_tipo` | enum: `ley`, `zona`, `no_sustancial`, `otra` | Usuario | F1 |
| `condicion_existe` / `condicion_cuantificable` | bool | Usuario | F2 |
| `reversion_existe` / `reversion_monto` | bool / decimal | Usuario | F3, Capa 2 |
| `vinculacion_supuestos` | lista de 1–8 | Usuario | F4 |
| `vinculacion_influyo` | bool | Usuario | F5 |
| `hay_identicas_aceptadas` | bool | Usuario | M2 |
| `hay_similares_aceptadas` | bool | Usuario | M3 |
| `invertir_4_5` | bool | Usuario | Cascada |
| `hay_reventa_mx_90d` | bool | Usuario | M4 |
| `costos_productor_disponibles` | bool | Usuario | M5 |
| `precio_total` | decimal | **Factura** | Capa 2 |
| `moneda` | ISO 4217 | **Factura** | Capa 2 |
| `fecha_factura` | fecha | **Factura** | Capa 2 |
| `incoterm` | enum | **Factura** | Capa 2 |
| `embalaje_en_factura` | decimal | **Factura** | Capa 2 |
| `partidas[]` | lista (descripción, cantidad, precio unitario, importe, origen) | **Factura** | Capa 2 |
| `flete`, `seguro`, `maniobras` | decimal | Usuario | Capa 2 |
| `comisiones_venta`, `assists`, `regalias` | decimal | Usuario | Capa 2 |
| `no_integrables_desglosados` | lista | Factura / Usuario | Capa 2 |
| `tipo_cambio` | decimal | Usuario o consulta externa | Capa 2 |

---

## 7. Cómo se ve una regla en el motor

Cada regla es un **SI… ENTONCES…** con su fundamento. Ese fundamento es lo que alimenta el **módulo de explicación**.

```text
REGLA F4_vinculacion_detectada
  SI   vinculacion_supuestos no está vacío
  ENTONCES  activar pregunta F5
  PORQUE   Art. 68 LA — existe al menos un supuesto de vinculación

REGLA F5_vinculacion_afecta
  SI   vinculacion_supuestos no está vacío
  Y    vinculacion_influyo = verdadero
  ENTONCES  descartar método 1
  PORQUE   Art. 67 fr. IV LA — la vinculación influyó en el precio

REGLA INC_flete_exw
  SI   metodo = 1
  Y    incoterm = EXW
  ENTONCES  sumar flete_origen + flete_internacional + seguro + maniobras
  PORQUE   Art. 65 fr. I inciso d) LA — gastos de transporte hasta territorio nacional
```

**Ejemplo de explicación que verá el usuario:**

> Se descartó el **método 1** porque comprador y vendedor están vinculados (art. 68, fr. V) y la vinculación influyó en el precio (art. 67, fr. IV). No se encontraron mercancías idénticas (art. 72) ni similares (art. 73). La mercancía se revende en México dentro de 90 días, por lo que se sugiere el **método 4, deductivo** (art. 74).

---

## 8. Preguntas abiertas para el experto

1. ¿Coincide con la lectura de que los campos marcados en la factura sirven para la **Capa 2** y que la selección del método depende de información externa?
2. En F5, ¿qué evidencia se acepta en la práctica para demostrar que la vinculación no influyó?
3. ¿Qué tan frecuente es en su experiencia salir del método 1? ¿Qué método secundario ve más?
4. ¿Cuál es el punto exacto hasta donde se suman flete y seguro, y cómo maneja los Incoterms del grupo D?
5. ¿Cuál es el fundamento que aplica para excluir intereses por financiamiento?
6. ¿Qué fecha de tipo de cambio usa en la operación típica?
7. ¿Puede compartir de 5 a 10 casos anonimizados (incluyendo al menos uno que no sea método 1) para la verificación?
