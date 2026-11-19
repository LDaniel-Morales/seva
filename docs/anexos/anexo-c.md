# Anexo C. Base de conocimiento del Sistema Experto de Valoración Aduanera (SEVA)

**Versión:** 0.1.2 · **Fecha:** 2026-11-19 · **Estado:** Borrador — pendiente de validación con el experto aduanero

Este anexo se genera automáticamente a partir del archivo `base_conocimiento.yaml`, el mismo que carga el motor de inferencia de SEVA. Por lo tanto, el contenido del anexo corresponde exactamente a la base de conocimiento implementada.

**Fundamento normativo:**

- Ley Aduanera (LA), arts. 56, 64 a 78
- Acuerdo relativo a la Aplicación del Artículo VII del GATT de 1994 (Acuerdo de Valoración de la OMC)
- Código Fiscal de la Federación (CFF), art. 20

## C.1 Estructura de las reglas

Cada regla sigue la forma **SI** (condiciones) → **ENTONCES** (acciones) → **PORQUE** (fundamento legal). Todas las condiciones de una regla deben cumplirse para que se active. El motor aplica encadenamiento hacia adelante: evalúa las reglas en orden de prioridad (mayor primero) y repite el ciclo mientras alguna regla agregue hechos nuevos.

Los identificadores siguen el formato `módulo-grupo-número`:

- **C1**: Capa 1 — Aplicabilidad del método de valor de transacción (filtros F0 a F5)
- **CM**: Cascada de métodos secundarios (métodos 2 a 6)
- **C2**: Capa 2 — Cálculo del valor en aduana por valor de transacción

## C.2 Supuestos provisionales

| ID | Tema | Decisión |
|---|---|---|
| SP-01 | Evidencia de que la vinculación no influyó en el precio (F5) | Se acepta la declaración del usuario como evidencia suficiente. |
| SP-02 | Incoterms del grupo D (DAP, DPU, DDP) | Se tratan como CIF: no se suman flete ni seguro; solo se restan los no integrables que vengan desglosados. |
| SP-03 | Intereses por financiamiento | Se restan solo si vienen desglosados del precio y pactados por escrito. |
| SP-04 | Tipo de cambio | Lo captura el usuario; SEVA no consulta fuentes externas. |

## C.3 Catálogo de hechos

| Hecho | Tipo | Valores | Fuente | Capa | Pregunta o descripción |
|---|---|---|---|---|---|
| `hay_compraventa` | bool | — | Usuario | C1 | ¿La mercancía fue comprada por el importador, con un precio pagado o por pagar? |
| `restriccion_existe` | bool | — | Usuario | C1 | ¿El vendedor limita el uso o la reventa de la mercancía? |
| `restriccion_tipo` | enum | {ley, zona, no_sustancial, otra} | Usuario | C1 | ¿De qué tipo es la restricción? (impuesta por ley/autoridad, solo limita la zona de reventa, no afecta sustancialmente el valor, u otra) |
| `condicion_existe` | bool | — | Usuario | C1 | ¿El precio está sujeto a alguna condición o contraprestación adicional? |
| `condicion_cuantificable` | bool | — | Usuario | C1 | ¿Se puede determinar en dinero el valor de esa condición? |
| `condicion_monto` | decimal | — | Usuario | C2 | ¿Cuál es el valor en dinero de la condición? (moneda de la factura) |
| `reversion_existe` | bool | — | Usuario | C1 | ¿Parte de lo que se obtenga por la reventa o el uso de la mercancía regresa al vendedor? |
| `reversion_cuantificable` | bool | — | Usuario | C1 | ¿Se conoce o se puede calcular el monto que regresa al vendedor? |
| `reversion_monto` | decimal | — | Usuario | C2 | ¿Cuál es el monto de la reversión? (moneda de la factura) |
| `vinculacion_supuestos` | lista | {1, 2, 3, 4, 5, 6, 7, 8} | Usuario | C1 | ¿Se cumple alguno de los supuestos de vinculación del art. 68 entre comprador y vendedor? (selección múltiple; vacío si ninguno) |
| `vinculacion_influyo` | bool | — | Usuario | C1 | ¿La vinculación influyó en el precio? (responda 'no' solo si puede demostrar que el precio equivale al pactado con un comprador no vinculado) |
| `hay_identicas_aceptadas` | bool | — | Usuario | CM | ¿Existen importaciones de mercancías idénticas, del mismo país de producción, en fechas cercanas y con valor aceptado por la aduana? |
| `hay_similares_aceptadas` | bool | — | Usuario | CM | ¿Existen importaciones de mercancías similares (mismas funciones, comercialmente intercambiables) con valor aceptado? |
| `invertir_4_5` | bool | — | Usuario | CM | ¿El importador solicita aplicar el método reconstruido antes que el deductivo? |
| `hay_reventa_mx_90d` | bool | — | Usuario | CM | ¿La mercancía (o una idéntica o similar) se revende en México a compradores no vinculados, en el mismo estado, dentro de 90 días, y se conoce el precio? |
| `costos_productor_disponibles` | bool | — | Usuario | CM | ¿El productor extranjero puede proporcionar información verificable de sus costos de producción? |
| `precio_total` | decimal | — | Factura | C2 | Total de la factura (moneda de la factura) |
| `moneda` | enum | {MXN, USD, EUR, otra} | Factura | C2 | Moneda de la factura (ISO 4217) |
| `fecha_factura` | fecha | — | Factura | C2 | Fecha de la factura |
| `incoterm` | enum | {EXW, FCA, FAS, FOB, CFR, CPT, CIF, CIP, DAP, DPU, DDP} | Factura | C2 | Incoterm pactado |
| `partidas` | lista | — | Factura | C2 | Partidas: descripción, cantidad, precio unitario, importe y origen |
| `embalaje_en_factura` | decimal | — | Factura | C2 | Importe de embalaje que ya viene facturado como partida (0 si no hay) |
| `origen_preferencial_declarado` | bool | — | Factura | C2 | ¿La factura incluye una declaración de origen preferencial? |
| `pagos_indirectos` | decimal | — | Usuario | C2 | Pagos al vendedor fuera de la factura como condición de la venta (0 si no hay) |
| `comisiones_venta` | decimal | — | Usuario | C2 | Comisiones y corretajes pagados por el importador, excepto comisiones de compra |
| `comisiones_compra` | decimal | — | Usuario | C2 | Comisiones de compra pagadas al agente propio del importador |
| `envases_no_incluidos` | decimal | — | Usuario | C2 | Costo de envases que forman un todo con la mercancía, no incluido en el precio |
| `embalaje_no_incluido` | decimal | — | Usuario | C2 | Gastos de embalaje (materiales y mano de obra) no incluidos en el precio |
| `carga_origen` | decimal | — | Usuario | C2 | Gastos de carga en las instalaciones del vendedor |
| `flete_origen` | decimal | — | Usuario | C2 | Flete interno en el país de origen hasta el punto de embarque |
| `flete_internacional` | decimal | — | Usuario | C2 | Flete internacional hasta territorio nacional |
| `seguro` | decimal | — | Usuario | C2 | Seguro de transporte hasta territorio nacional |
| `gastos_conexos` | decimal | — | Usuario | C2 | Gastos conexos al transporte (manejo, carga y descarga) hasta territorio nacional |
| `assists` | decimal | — | Usuario | C2 | Valor de bienes o servicios aportados por el importador gratis o a precio reducido (moldes, herramientas, diseño fuera de México) |
| `regalias` | decimal | — | Usuario | C2 | Regalías o derechos de licencia pagados como condición de la venta |
| `no_integrables_post_importacion` | decimal | — | Usuario | C2 | Gastos incluidos y desglosados en la factura por construcción, instalación, armado, montaje, mantenimiento o asistencia técnica posteriores a la importación |
| `flete_seguro_en_mexico` | decimal | — | Usuario | C2 | Transporte, seguro y gastos conexos dentro de México, incluidos y desglosados en la factura |
| `contribuciones_mx` | decimal | — | Usuario | C2 | Contribuciones o cuotas compensatorias mexicanas incluidas y desglosadas en la factura |
| `intereses_desglosados` | decimal | — | Usuario | C2 | Intereses por financiamiento incluidos y desglosados en la factura |
| `intereses_pactados_por_escrito` | bool | — | Usuario | C2 | ¿El financiamiento está pactado por escrito? |
| `tipo_cambio` | decimal | — | Usuario | C2 | Tipo de cambio aplicable a pesos mexicanos |
| `vinculados` | bool | — | Derivado (motor) | C1 | — |
| `f1_superado` | bool | — | Derivado (motor) | C1 | — |
| `f2_superado` | bool | — | Derivado (motor) | C1 | — |
| `f3_superado` | bool | — | Derivado (motor) | C1 | — |
| `f5_superado` | bool | — | Derivado (motor) | C1 | — |
| `metodos_descartados` | lista | — | Derivado (motor) | CM | — |
| `metodo_1_aplica` | bool | — | Derivado (motor) | C1 | — |
| `cascada_activa` | bool | — | Derivado (motor) | CM | — |
| `metodo_sugerido` | enum | {1, 2, 3, 4, 5, 6} | Derivado (motor) | CM | — |
| `incrementables` | lista | — | Derivado (motor) | C2 | — |
| `no_integrables` | lista | — | Derivado (motor) | C2 | — |
| `valor_aduana_moneda_factura` | decimal | — | Derivado (motor) | C2 | — |
| `valor_aduana_mxn` | decimal | — | Derivado (motor) | C2 | — |

### C.3.1 Ayuda de las preguntas

Explicación que la interfaz muestra en «¿Qué significa esto?». Borrador pendiente de revisión del experto aduanero.

| Hecho | Explicación | Ejemplo | Artículo |
|---|---|---|---|
| `hay_compraventa` | El método 1 parte del precio de una venta. Si la mercancía no se compró, por ejemplo porque es una muestra gratuita, un envío en consignación o un préstamo, no existe un precio que usar y se pasa al siguiente método. | Una factura comercial normal entre comprador y vendedor sí es compraventa; un envío entre sucursales de la misma empresa no lo es. | Art. 64 LA |
| `restriccion_existe` | Si el vendedor le impone condiciones sobre lo que puede hacer con la mercancía, el precio refleja esas condiciones y no el valor real. Después se pregunta de qué tipo es, porque algunas restricciones sí se permiten. | Que el vendedor prohíba revender la mercancía a cualquier persona es una restricción. | Art. 67 fr. I LA |
| `restriccion_tipo` | Hay tres restricciones que no impiden usar el método 1: las que impone la ley o la autoridad mexicana, las que solo limitan la zona geográfica de reventa y las que no afectan sustancialmente el valor. Cualquier otra lo descarta. | Una NOM que limita el uso de un producto es una restricción impuesta por la ley y no cuenta. | Art. 67 fr. I LA |
| `condicion_existe` | Algunas ventas se cierran con una condición: «se lo vendo a este precio si también me compra otra cosa». Si existe una condición así, después se pregunta si se puede traducir a dinero. | El vendedor fija un precio bajo a condición de que el comprador adquiera otras mercancías en cantidades determinadas. | Art. 67 fr. II LA |
| `condicion_cuantificable` | Si el valor de la condición se puede expresar en dinero, se toma en cuenta y el método 1 sigue siendo válido. Si no se puede, no se sabe cuánto vale realmente la mercancía y el método 1 se descarta. | — | Art. 67 fr. II LA |
| `condicion_monto` | Es el valor en dinero de la condición, en la moneda de la factura. Forma parte del precio pagado. | — | Art. 64 LA |
| `reversion_existe` | Si parte de lo que usted obtenga al revender o usar la mercancía en México regresa al vendedor, ese monto también es parte del precio. | «Cuando revenda esto en México, me entrega el 10 % de lo que gane.» | Art. 67 fr. III LA |
| `reversion_cuantificable` | Si se conoce o se puede calcular el monto que regresa al vendedor, se suma como incrementable y el método 1 sigue siendo válido. Si no se puede calcular, el método 1 se descarta. | — | Art. 67 fr. III LA |
| `reversion_monto` | Monto que regresa al vendedor por la reventa o el uso de la mercancía, en la moneda de la factura. Se suma al precio como incrementable. | — | Art. 65 fr. IV LA |
| `vinculacion_supuestos` | Dos personas están vinculadas cuando existe entre ellas una relación de control, de propiedad, laboral o familiar. La ley enumera ocho supuestos; basta con que se cumpla uno. Estar vinculados no descarta el método 1 por sí mismo: después se pregunta si la relación influyó en el precio. | Una empresa mexicana que compra a su casa matriz en otro país. | Art. 68 LA |
| `vinculacion_influyo` | Estar vinculados no descalifica el precio; solo importa si la relación lo alteró. Se puede demostrar que no influyó cuando el precio se fijó igual que con clientes no vinculados, o cuando se parece a valores aceptados antes para mercancías idénticas o similares. | — | Art. 67 fr. IV LA |
| `hay_identicas_aceptadas` | Si alguien más importó exactamente la misma mercancía hace poco y la aduana aceptó su valor, se puede usar ese valor. Deben ser iguales en todo, producidas en el mismo país y exportadas a México en fechas cercanas. | Otro importador trajo el mismo modelo de computadora, del mismo fabricante, el mes pasado. | Art. 72 LA |
| `hay_similares_aceptadas` | Si no hay mercancías idénticas, se buscan similares: no son iguales, pero cumplen las mismas funciones y son comercialmente intercambiables. Se consideran la calidad, el prestigio comercial y la marca. | Un modelo equivalente de otra marca, con la misma función y especificaciones parecidas. | Art. 73 LA |
| `invertir_4_5` | La ley permite que el importador pida aplicar el método reconstruido (5) antes que el deductivo (4). Si no lo pidió, se sigue el orden normal. | — | Art. 71 LA |
| `hay_reventa_mx_90d` | El método deductivo parte del precio al que se revende la mercancía en México y le resta, hacia atrás, las utilidades, los gastos, los fletes internos y los impuestos, hasta llegar al valor en la frontera. | La mercancía se vende a distribuidores no vinculados en México dentro de los 90 días siguientes a la importación. | Art. 74 LA |
| `costos_productor_disponibles` | El método reconstruido arma el valor como una receta: materiales y fabricación, más gastos generales y la utilidad normal del productor, más transporte. Exige que el productor extranjero comparta sus costos de forma verificable, lo cual es poco común. | — | Art. 77 LA |
| `pagos_indirectos` | Son pagos que el comprador hace al vendedor, o a un tercero en beneficio del vendedor, fuera de la factura y como condición de la venta. Forman parte del precio pagado. Escriba 0 si no hay. | El importador liquida una deuda del vendedor como parte del trato. | Art. 64 LA |
| `comisiones_venta` | Las comisiones y corretajes que paga el importador se suman al precio, salvo las comisiones de compra (las que paga a su propio agente por representarlo). Escriba 0 si no hay. | Una comisión que el importador paga al agente del vendedor. | Art. 65 fr. I a) LA |
| `comisiones_compra` | Es lo que el importador paga a su propio agente por representarlo en la compra. No se suma al precio; se pide para distinguirla de las demás comisiones. Escriba 0 si no hay. | — | Art. 65 fr. I a) LA |
| `envases_no_incluidos` | Costo de los envases que, para efectos aduaneros, forman un todo con la mercancía, si no viene incluido en el precio. Se suma como incrementable. Escriba 0 si no hay. | — | Art. 65 fr. I b) LA |
| `embalaje_no_incluido` | Gastos de embalaje (materiales y mano de obra) que el importador pagó aparte. Si el embalaje ya viene facturado en el precio, no se vuelve a sumar. Escriba 0 si no hay. | — | Art. 65 fr. I c) LA |
| `carga_origen` | Gastos de carga de la mercancía en las instalaciones del vendedor que no estén incluidos en el precio. Se suman hasta el lugar de entrada a México. Escriba 0 si el Incoterm ya los incluye. | — | Art. 65 fr. I d) LA |
| `flete_origen` | Flete dentro del país de origen hasta el punto de embarque, si no está incluido en el precio. Escriba 0 si el Incoterm ya lo incluye. | — | Art. 65 fr. I d) LA |
| `flete_internacional` | Flete desde el punto de embarque hasta la entrada a territorio nacional, si no está incluido en el precio. Escriba 0 si el Incoterm ya lo incluye (grupos C y D). | — | Art. 65 fr. I d) LA |
| `seguro` | Seguro de la mercancía hasta la entrada a territorio nacional, si no está incluido en el precio. Escriba 0 si el Incoterm ya lo incluye (CIF, CIP y grupo D). | — | Art. 65 fr. I d) LA |
| `gastos_conexos` | Gastos de manejo, carga y descarga ligados al transporte hasta la entrada a territorio nacional, si no están incluidos en el precio. Escriba 0 si no hay. | — | Art. 65 fr. I d) LA |
| `assists` | Bienes o servicios que el importador entregó al productor gratis o a precio reducido para fabricar la mercancía, como moldes, matrices, herramientas o diseños hechos fuera de México. Su valor se suma al precio. Escriba 0 si no hay. | El importador envía al fabricante extranjero los moldes para producir las piezas. | Art. 65 fr. II LA |
| `regalias` | Regalías o derechos de licencia relacionados con la mercancía que el importador paga como condición de la venta, por ejemplo por patentes, marcas o derechos de autor. Se suman al precio. Escriba 0 si no hay. | — | Art. 65 fr. III LA |
| `no_integrables_post_importacion` | Gastos de construcción, instalación, armado, montaje, mantenimiento o asistencia técnica realizados después de la importación. Se restan solo si vienen incluidos y desglosados en la factura. Escriba 0 si no hay. | La factura distingue el precio de una máquina y el servicio de montaje en la planta del importador. | Art. 66 fr. I a) LA |
| `flete_seguro_en_mexico` | Transporte, seguro y gastos conexos dentro de México, después de la entrada al país. Se restan solo si vienen incluidos y desglosados en la factura. Escriba 0 si no hay. | — | Art. 66 fr. I b) LA |
| `contribuciones_mx` | Contribuciones y cuotas compensatorias que se pagan en México por la importación. Se restan solo si vienen incluidas y desglosadas en la factura. Escriba 0 si no hay. | — | Art. 66 fr. I c) LA |
| `intereses_desglosados` | Intereses por financiar la compra. Se restan solo si vienen desglosados en la factura y el financiamiento está pactado por escrito (supuesto SP-03). Escriba 0 si no hay. | — | Art. 66 LA |
| `intereses_pactados_por_escrito` | Los intereses solo se restan si el financiamiento está pactado por escrito. Si no, se quedan en el valor (supuesto SP-03). | — | Art. 66 LA |
| `tipo_cambio` | Tipo de cambio para convertir el valor a pesos. Use el que publica el Banco de México en el Diario Oficial de la Federación el día hábil anterior al que corresponde. SEVA no lo consulta: usted lo captura (supuesto SP-04). | 21.0000 pesos por euro. | Art. 56 LA; Art. 20 CFF |

## C.4 Reglas

### C.4.1 Capa 1 — Aplicabilidad del método de valor de transacción (filtros F0 a F5) (17 reglas)

| ID | Nombre | SI | ENTONCES | Fundamento |
|---|---|---|---|---|
| C1-F0-01 | No existe compraventa para exportación | `hay_compraventa` = falso | descartar método 1 | Art. 64 LA; Art. 1.1 Acuerdo OMC |
| C1-F1-00 | Sin restricciones | `metodos_descartados` no contiene 1<br>Y `restriccion_existe` = falso | asignar `f1_superado` = verdadero | Art. 67 fr. I LA; Art. 1.1 a) Acuerdo OMC |
| C1-F1-01 | Restricción no permitida | `metodos_descartados` no contiene 1<br>Y `restriccion_existe` = verdadero<br>Y `restriccion_tipo` = otra | descartar método 1 | Art. 67 fr. I LA; Art. 1.1 a) Acuerdo OMC |
| C1-F1-02 | Restricción permitida | `metodos_descartados` no contiene 1<br>Y `restriccion_existe` = verdadero<br>Y `restriccion_tipo` ∈ {ley, zona, no_sustancial} | asignar `f1_superado` = verdadero<br>nota: La restricción declarada es de las permitidas y no impide aplicar el valor de transacción. | Art. 67 fr. I incisos a) a c) LA; Art. 1.1 a) i) a iii) Acuerdo OMC |
| C1-F2-00 | Sin condiciones | `metodos_descartados` no contiene 1<br>Y `condicion_existe` = falso | asignar `f2_superado` = verdadero | Art. 67 fr. II LA; Art. 1.1 b) Acuerdo OMC |
| C1-F2-01 | Condición no cuantificable | `metodos_descartados` no contiene 1<br>Y `condicion_existe` = verdadero<br>Y `condicion_cuantificable` = falso | descartar método 1 | Art. 67 fr. II LA; Art. 1.1 b) Acuerdo OMC |
| C1-F2-02 | Condición cuantificable | `metodos_descartados` no contiene 1<br>Y `condicion_existe` = verdadero<br>Y `condicion_cuantificable` = verdadero | asignar `f2_superado` = verdadero<br>nota: El valor de la condición forma parte del precio pagado y se integra en la Capa 2. | Art. 64 LA; Nota interpretativa al Art. 1.1 b) Acuerdo OMC |
| C1-F3-00 | Sin reversión | `metodos_descartados` no contiene 1<br>Y `reversion_existe` = falso | asignar `f3_superado` = verdadero | Art. 67 fr. III LA; Art. 1.1 c) Acuerdo OMC |
| C1-F3-01 | Reversión no cuantificable | `metodos_descartados` no contiene 1<br>Y `reversion_existe` = verdadero<br>Y `reversion_cuantificable` = falso | descartar método 1 | Art. 67 fr. III LA; Art. 1.1 c) Acuerdo OMC |
| C1-F3-02 | Reversión cuantificable | `metodos_descartados` no contiene 1<br>Y `reversion_existe` = verdadero<br>Y `reversion_cuantificable` = verdadero | asignar `f3_superado` = verdadero<br>nota: La reversión es cuantificable; se sumará como incrementable en la Capa 2. | Art. 67 fr. III y Art. 65 fr. IV LA; Art. 8.1 d) Acuerdo OMC |
| C1-F4-01 | Existe vinculación | `metodos_descartados` no contiene 1<br>Y `vinculacion_supuestos` no está vacío | asignar `vinculados` = verdadero | Art. 68 LA; Art. 15.4 Acuerdo OMC |
| C1-F4-02 | No existe vinculación | `metodos_descartados` no contiene 1<br>Y `vinculacion_supuestos` está vacío | asignar `vinculados` = falso | Art. 68 LA; Art. 15.4 Acuerdo OMC |
| C1-F5-00 | Sin vinculación que evaluar | `metodos_descartados` no contiene 1<br>Y `vinculados` = falso | asignar `f5_superado` = verdadero | Art. 67 fr. IV LA; Art. 1.1 d) Acuerdo OMC |
| C1-F5-01 | Vinculación que influyó en el precio | `metodos_descartados` no contiene 1<br>Y `vinculados` = verdadero<br>Y `vinculacion_influyo` = verdadero | descartar método 1 | Art. 67 fr. IV LA; Art. 1.1 d) y 1.2 Acuerdo OMC |
| C1-F5-02 | Vinculación sin influencia en el precio | `metodos_descartados` no contiene 1<br>Y `vinculados` = verdadero<br>Y `vinculacion_influyo` = falso | asignar `f5_superado` = verdadero<br>nota: Se acepta el precio con base en la declaración del usuario de que la vinculación no influyó (SP-01). | Art. 67 fr. IV LA; Art. 1.2 Acuerdo OMC; Supuesto SP-01 |
| C1-FIN-01 | Método 1 aplicable | `hay_compraventa` = verdadero<br>Y `f1_superado` = verdadero<br>Y `f2_superado` = verdadero<br>Y `f3_superado` = verdadero<br>Y `f5_superado` = verdadero<br>Y `metodos_descartados` no contiene 1 | asignar `metodo_1_aplica` = verdadero<br>sugerir método 1 | Arts. 64 y 67 LA; Art. 1 Acuerdo OMC |
| C1-FIN-02 | Activar cascada de métodos | `metodos_descartados` contiene 1 | asignar `metodo_1_aplica` = falso<br>asignar `cascada_activa` = verdadero | Art. 71 LA; Art. 2 Acuerdo OMC |

### C.4.2 Cascada de métodos secundarios (métodos 2 a 6) (11 reglas)

| ID | Nombre | SI | ENTONCES | Fundamento |
|---|---|---|---|---|
| CM-M2-01 | Mercancías idénticas disponibles | `cascada_activa` = verdadero<br>Y `metodo_sugerido` aún no se determina<br>Y `hay_identicas_aceptadas` = verdadero | sugerir método 2<br>nota: Si hay varias importaciones idénticas, se toma el valor de transacción más bajo. | Arts. 71 fr. I y 72 LA; Art. 2 Acuerdo OMC |
| CM-M2-02 | Sin mercancías idénticas | `cascada_activa` = verdadero<br>Y `metodo_sugerido` aún no se determina<br>Y `hay_identicas_aceptadas` = falso | descartar método 2 | Art. 72 LA; Art. 2 Acuerdo OMC |
| CM-M3-01 | Mercancías similares disponibles | `metodos_descartados` contiene 2<br>Y `metodo_sugerido` aún no se determina<br>Y `hay_similares_aceptadas` = verdadero | sugerir método 3 | Arts. 71 fr. II y 73 LA; Art. 3 Acuerdo OMC |
| CM-M3-02 | Sin mercancías similares | `metodos_descartados` contiene 2<br>Y `metodo_sugerido` aún no se determina<br>Y `hay_similares_aceptadas` = falso | descartar método 3 | Art. 73 LA; Art. 3 Acuerdo OMC |
| CM-M4-01 | Deductivo aplicable (orden normal) | `metodos_descartados` contiene 3<br>Y `invertir_4_5` = falso<br>Y `metodo_sugerido` aún no se determina<br>Y `hay_reventa_mx_90d` = verdadero | sugerir método 4<br>nota: Al precio de reventa se le restan comisiones o utilidades y gastos generales, fletes y seguros en México, y contribuciones de importación. | Arts. 71 fr. III, 74 y 75 LA; Art. 5 Acuerdo OMC |
| CM-M4-02 | Deductivo aplicable (orden invertido) | `invertir_4_5` = verdadero<br>Y `metodos_descartados` contiene 5<br>Y `metodo_sugerido` aún no se determina<br>Y `hay_reventa_mx_90d` = verdadero | sugerir método 4 | Arts. 71 último párrafo, 74 y 75 LA; Art. 4 y 5 Acuerdo OMC |
| CM-M4-03 | Deductivo no aplicable | `metodos_descartados` contiene 3<br>Y `metodo_sugerido` aún no se determina<br>Y `hay_reventa_mx_90d` = falso | descartar método 4 | Arts. 74 y 75 LA; Art. 5 Acuerdo OMC |
| CM-M5-01 | Reconstruido aplicable (orden normal) | `invertir_4_5` = falso<br>Y `metodos_descartados` contiene 4<br>Y `metodo_sugerido` aún no se determina<br>Y `costos_productor_disponibles` = verdadero | sugerir método 5 | Arts. 71 fr. IV y 77 LA; Art. 6 Acuerdo OMC |
| CM-M5-02 | Reconstruido aplicable (orden invertido) | `invertir_4_5` = verdadero<br>Y `metodos_descartados` contiene 3<br>Y `metodo_sugerido` aún no se determina<br>Y `costos_productor_disponibles` = verdadero | sugerir método 5 | Arts. 71 último párrafo y 77 LA; Arts. 4 y 6 Acuerdo OMC |
| CM-M5-03 | Reconstruido no aplicable | `metodos_descartados` contiene 3<br>Y `metodo_sugerido` aún no se determina<br>Y `costos_productor_disponibles` = falso | descartar método 5 | Art. 77 LA; Art. 6 Acuerdo OMC |
| CM-M6-01 | Último recurso | `metodos_descartados` contiene 4<br>Y `metodos_descartados` contiene 5<br>Y `metodo_sugerido` aún no se determina | sugerir método 6<br>nota: No pueden usarse como base: precios de mercancías producidas en México, el más alto de dos valores, precios del mercado interno del país exportador, costos distintos del método reconstruido, precios de exportación a terceros países ni valores mínimos o arbitrarios. | Arts. 71 fr. V y 78 LA; Art. 7 Acuerdo OMC |

### C.4.3 Capa 2 — Cálculo del valor en aduana por valor de transacción (22 reglas)

| ID | Nombre | SI | ENTONCES | Fundamento |
|---|---|---|---|---|
| C2-PRE-01 | Precio pagado o por pagar | `metodo_1_aplica` = verdadero<br>Y `condicion_existe` = falso | `valor_aduana_moneda_factura` = `precio_total + pagos_indirectos` | Art. 64 LA; Art. 1 y Nota interpretativa al Art. 1 Acuerdo OMC |
| C2-PRE-02 | Precio pagado con condición cuantificable | `metodo_1_aplica` = verdadero<br>Y `condicion_existe` = verdadero<br>Y `condicion_cuantificable` = verdadero | `valor_aduana_moneda_factura` = `precio_total + pagos_indirectos + condicion_monto` | Art. 64 LA; Art. 1 y Nota interpretativa al Art. 1 b) Acuerdo OMC |
| C2-INC-01 | Comisiones de venta | `metodo_1_aplica` = verdadero<br>Y `comisiones_venta` > 0 | sumar `comisiones_venta` | Art. 65 fr. I inciso a) LA; Art. 8.1 a) i) Acuerdo OMC |
| C2-INC-02 | Envases no incluidos | `metodo_1_aplica` = verdadero<br>Y `envases_no_incluidos` > 0 | sumar `envases_no_incluidos` | Art. 65 fr. I inciso b) LA; Art. 8.1 a) ii) Acuerdo OMC |
| C2-INC-03 | Embalaje no incluido | `metodo_1_aplica` = verdadero<br>Y `embalaje_no_incluido` > 0 | sumar `embalaje_no_incluido` | Art. 65 fr. I inciso c) LA; Art. 8.1 a) iii) Acuerdo OMC |
| C2-INC-04 | Embalaje ya facturado | `metodo_1_aplica` = verdadero<br>Y `embalaje_en_factura` > 0 | nota: El embalaje ya viene facturado como partida y forma parte del precio; no se suma de nuevo. | Art. 65 fr. I inciso c) LA |
| C2-INC-05 | Transporte en EXW | `metodo_1_aplica` = verdadero<br>Y `incoterm` = EXW | sumar `carga_origen` + `flete_origen` + `flete_internacional` + `seguro` + `gastos_conexos` | Arts. 56 fr. I y 65 fr. I inciso d) LA; Art. 8.2 Acuerdo OMC |
| C2-INC-06 | Transporte en FCA, FAS y FOB | `metodo_1_aplica` = verdadero<br>Y `incoterm` ∈ {FCA, FAS, FOB} | sumar `flete_internacional` + `seguro` + `gastos_conexos` | Arts. 56 fr. I y 65 fr. I inciso d) LA; Art. 8.2 Acuerdo OMC |
| C2-INC-07 | Transporte en CFR y CPT | `metodo_1_aplica` = verdadero<br>Y `incoterm` ∈ {CFR, CPT} | sumar `seguro` | Art. 65 fr. I inciso d) LA; Art. 8.2 b) Acuerdo OMC |
| C2-INC-08 | Transporte en CIF y CIP | `metodo_1_aplica` = verdadero<br>Y `incoterm` ∈ {CIF, CIP} | nota: El precio ya incluye flete y seguro hasta destino; no se suman. | Art. 65 fr. I inciso d) LA; Art. 8.2 Acuerdo OMC |
| C2-INC-09 | Transporte en grupo D | `metodo_1_aplica` = verdadero<br>Y `incoterm` ∈ {DAP, DPU, DDP} | nota: Incoterm del grupo D tratado como CIF (SP-02); revisar que los conceptos posteriores a la llegada vengan desglosados para restarlos. | Arts. 65 fr. I inciso d) y 66 LA; Supuesto SP-02 |
| C2-INC-10 | Bienes y servicios aportados (assists) | `metodo_1_aplica` = verdadero<br>Y `assists` > 0 | sumar `assists` | Art. 65 fr. II LA; Art. 8.1 b) Acuerdo OMC |
| C2-INC-11 | Regalías y licencias | `metodo_1_aplica` = verdadero<br>Y `regalias` > 0 | sumar `regalias` | Art. 65 fr. III LA; Art. 8.1 c) Acuerdo OMC |
| C2-INC-12 | Reversión al vendedor | `metodo_1_aplica` = verdadero<br>Y `reversion_existe` = verdadero<br>Y `reversion_cuantificable` = verdadero<br>Y `reversion_monto` > 0 | sumar `reversion_monto` | Art. 65 fr. IV LA; Art. 8.1 d) Acuerdo OMC |
| C2-NOI-01 | Servicios posteriores a la importación | `metodo_1_aplica` = verdadero<br>Y `no_integrables_post_importacion` > 0 | restar `no_integrables_post_importacion` | Art. 66 fr. I inciso a) LA; Nota interpretativa al Art. 1 Acuerdo OMC |
| C2-NOI-02 | Transporte dentro de México | `metodo_1_aplica` = verdadero<br>Y `flete_seguro_en_mexico` > 0 | restar `flete_seguro_en_mexico` | Art. 66 fr. I inciso b) LA; Nota interpretativa al Art. 1 Acuerdo OMC |
| C2-NOI-03 | Contribuciones mexicanas | `metodo_1_aplica` = verdadero<br>Y `contribuciones_mx` > 0 | restar `contribuciones_mx` | Art. 66 fr. I inciso c) LA; Nota interpretativa al Art. 1 Acuerdo OMC |
| C2-NOI-04 | Intereses por financiamiento | `metodo_1_aplica` = verdadero<br>Y `intereses_desglosados` > 0<br>Y `intereses_pactados_por_escrito` = verdadero | restar `intereses_desglosados` | Decisión del Comité de Valoración en Aduana de la OMC sobre intereses; Supuesto SP-03 (fundamento nacional por confirmar) |
| C2-TC-01 | Conversión a pesos | `metodo_1_aplica` = verdadero<br>Y `moneda` ≠ MXN | `valor_aduana_mxn` = `valor_aduana_moneda_factura * tipo_cambio` | Art. 56 LA; Art. 20 CFF; Supuesto SP-04 |
| C2-TC-02 | Factura en pesos | `metodo_1_aplica` = verdadero<br>Y `moneda` = MXN | `valor_aduana_mxn` = `valor_aduana_moneda_factura` | Art. 56 LA |
| C2-NOT-01 | Origen preferencial | `origen_preferencial_declarado` = verdadero | nota: La declaración de origen preferencial no modifica el valor en aduana; es relevante para la tasa arancelaria preferencial (p. ej., TLCUEM). | Arts. 64 a 66 LA (por exclusión) |
| C2-NOT-02 | Comisiones de compra | `metodo_1_aplica` = verdadero<br>Y `comisiones_compra` > 0 | nota: Las comisiones de compra no se suman al valor en aduana. | Art. 65 fr. I inciso a) LA; Art. 8.1 a) i) Acuerdo OMC |

## C.5 Explicaciones presentadas al usuario

| ID | Explicación |
|---|---|
| C1-F0-01 | No hubo una compraventa para exportación a México, por lo que no existe un precio que sirva de base para el valor de transacción. |
| C1-F1-00 | El vendedor no impone restricciones al uso o la reventa de la mercancía. |
| C1-F1-01 | El vendedor impone una restricción al uso o reventa que no está entre las permitidas, por lo que el precio no refleja el valor real de la mercancía. |
| C1-F1-02 | La restricción existe, pero es de las que la ley permite (impuesta por la autoridad, limitada a una zona de reventa o sin efecto sustancial en el valor). |
| C1-F2-00 | El precio no está sujeto a condiciones o contraprestaciones adicionales. |
| C1-F2-01 | El precio depende de una condición o contraprestación cuyo valor no puede determinarse. |
| C1-F2-02 | La condición se puede valorar en dinero, por lo que el método 1 sigue siendo aplicable y su valor se suma al precio. |
| C1-F3-00 | Ninguna parte del producto de la reventa o del uso de la mercancía regresa al vendedor. |
| C1-F3-01 | Parte del producto de la reventa o uso regresa al vendedor y su monto no puede determinarse. |
| C1-F3-02 | Existe reversión al vendedor, pero su monto se conoce, por lo que se ajusta el precio en lugar de descartar el método. |
| C1-F4-01 | Comprador y vendedor cumplen al menos uno de los supuestos de vinculación; se debe evaluar si la vinculación influyó en el precio. |
| C1-F4-02 | No se cumple ningún supuesto de vinculación entre comprador y vendedor. |
| C1-F5-00 | Comprador y vendedor no están vinculados, por lo que el precio no pudo verse influido por una vinculación. |
| C1-F5-01 | Comprador y vendedor están vinculados y la vinculación influyó en el precio. |
| C1-F5-02 | Aunque existe vinculación, se declaró que no influyó en el precio, por lo que el método 1 sigue siendo aplicable. |
| C1-FIN-01 | La operación supera los cinco filtros, por lo que el valor en aduana se determina con el valor de transacción. |
| C1-FIN-02 | Al descartarse el valor de transacción, se aplican los métodos secundarios en orden sucesivo y por exclusión. |
| CM-M2-01 | Existen importaciones de mercancías idénticas con valor aceptado, por lo que se usa su valor de transacción. |
| CM-M2-02 | No se cuenta con importaciones de mercancías idénticas con valor aceptado. |
| CM-M3-01 | Existen importaciones de mercancías similares con valor aceptado, por lo que se usa su valor de transacción. |
| CM-M3-02 | No se cuenta con importaciones de mercancías similares con valor aceptado. |
| CM-M4-01 | La mercancía se revende en México a compradores no vinculados dentro de 90 días; el valor se obtiene restando al precio de reventa los conceptos posteriores a la importación. |
| CM-M4-02 | A petición del importador se evaluó primero el método reconstruido; al no ser aplicable, se usa el deductivo. |
| CM-M4-03 | No hay reventa en México en las condiciones requeridas para el método deductivo. |
| CM-M5-01 | El productor proporciona sus costos, por lo que el valor se reconstruye sumando materiales, fabricación, gastos generales, utilidad y transporte. |
| CM-M5-02 | A petición del importador se aplica el método reconstruido antes que el deductivo, y el productor proporciona sus costos. |
| CM-M5-03 | No se cuenta con información verificable de costos del productor extranjero. |
| CM-M6-01 | Ningún método anterior es aplicable; se aplican los métodos anteriores con flexibilidad razonable, respetando las prohibiciones legales. |
| C2-PRE-01 | La base es el total pagado o por pagar al vendedor, incluidos los pagos indirectos. |
| C2-PRE-02 | La base es el total pagado o por pagar al vendedor, incluidos los pagos indirectos y el valor de la condición cuantificable. |
| C2-INC-01 | Las comisiones y corretajes pagados por el importador, distintos de las comisiones de compra, forman parte del valor. |
| C2-INC-02 | El costo de los envases que forman un todo con la mercancía se suma si no venía en el precio. |
| C2-INC-03 | Los gastos de embalaje se suman si no venían en el precio. |
| C2-INC-04 | Evita contar dos veces el embalaje que ya forma parte del total de la factura. |
| C2-INC-05 | En EXW el precio no incluye ningún transporte: se suman carga, flete en origen, flete internacional, seguro y gastos conexos hasta territorio nacional. |
| C2-INC-06 | El vendedor entrega en origen: se suman flete internacional, seguro y gastos conexos hasta territorio nacional. |
| C2-INC-07 | El precio ya incluye el flete hasta destino; solo se suma el seguro. |
| C2-INC-08 | Flete y seguro ya forman parte del precio pactado. |
| C2-INC-09 | El precio ya incluye la entrega en México; no se suma transporte y se restan los conceptos posteriores si están desglosados. |
| C2-INC-10 | Los bienes o servicios que el importador aportó gratis o a precio reducido para producir la mercancía forman parte del valor. |
| C2-INC-11 | Las regalías pagadas como condición de la venta forman parte del valor. |
| C2-INC-12 | La parte del producto de la reventa que regresa al vendedor forma parte del valor. |
| C2-NOI-01 | La instalación, montaje, mantenimiento o asistencia técnica posteriores a la importación no forman parte del valor si vienen desglosados. |
| C2-NOI-02 | El transporte y seguro posteriores a la llegada a México no forman parte del valor si vienen desglosados. |
| C2-NOI-03 | Las contribuciones y cuotas compensatorias mexicanas no forman parte del valor si vienen desglosadas. |
| C2-NOI-04 | Los intereses por financiamiento pactados por escrito y desglosados no forman parte del valor. |
| C2-TC-01 | El valor en moneda extranjera se convierte a pesos con el tipo de cambio aplicable. |
| C2-TC-02 | La factura ya está en pesos; no se requiere conversión. |
| C2-NOT-01 | El origen de la mercancía afecta el arancel aplicable, no la base gravable. |
| C2-NOT-02 | La ley excluye expresamente las comisiones pagadas al agente propio del comprador. |

**Total de reglas:** 50 · **Total de hechos:** 54
