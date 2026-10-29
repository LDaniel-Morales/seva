# Validación de la base de conocimiento con el experto aduanero

Guía y minuta de la sesión de la tarjeta **E5-T15**. Antes de la sesión, el equipo revisa este documento; durante la sesión se llenan las columnas de respuesta y decisión; al terminar, la minuta se sube al repositorio y alimenta la tarjeta **E5-T29** (base de conocimiento v0.2.0).

**Regla:** solo se cambian el YAML y los supuestos en lo que el experto valide en esta minuta (ver CLAUDE.md §3).

## Datos de la sesión

| Dato | Valor |
|---|---|
| Fecha | |
| Duración | 60 minutos |
| Experto | |
| Equipo | |
| Base revisada | `knowledge/base_conocimiento.yaml` v0.1.1 (50 reglas) |
| Material de apoyo | `docs/arbol-decision-seva.md` y `docs/anexos/anexo-c.md` |

## Agenda

| Bloque | Tiempo | Tema |
|---|---|---|
| 1 | 5 min | Qué hace SEVA y cómo se ve el resultado (método sugerido, cálculo y fundamento) |
| 2 | 20 min | Preguntas abiertas (sección 1) |
| 3 | 15 min | Supuestos provisionales SP-01 a SP-04 (sección 2) |
| 4 | 10 min | Recorrido del caso Air Power → Italcer con el árbol de decisión |
| 5 | 10 min | Casos de prueba y acuerdos (secciones 3 y 4) |

---

## 1. Preguntas abiertas

Tomadas de `docs/arbol-decision-seva.md` §8. La columna "Reglas" indica qué parte de la base cambia según la respuesta.

| # | Pregunta | Reglas | Respuesta del experto | Decisión |
|---|---|---|---|---|
| P1 | ¿Coincide con la lectura de que los campos marcados en la factura sirven para la **Capa 2** y que la selección del método depende de información externa? | Catálogo de hechos (`fuente`) | | |
| P2 | En F5, ¿qué evidencia se acepta en la práctica para demostrar que la vinculación no influyó? ¿Basta la declaración del importador en la manifestación de valor? | C1-F5-01, C1-F5-02 · SP-01 | | |
| P3 | ¿Qué tan frecuente es salir del método 1? ¿Qué método secundario ve más? | Prioridad de pruebas (E1-T21) | | |
| P4 | ¿Cuál es el punto exacto hasta donde se suman flete y seguro (art. 56, fr. I)? ¿Cómo se manejan en la práctica DAP, DPU y DDP? | C2-INC-05 a C2-INC-09 · SP-02 | | |
| P5 | ¿Cuál es el fundamento para excluir intereses por financiamiento (pagos diferidos)? | C2-NOI-04 · SP-03 | | |
| P6 | ¿Qué fecha de tipo de cambio se usa en la operación típica? | C2-TC-01 · SP-04 | | |
| P7 | ¿Puede compartir de 5 a 10 casos anonimizados, incluido al menos uno que no sea método 1? | Sección 3 | | |

## 2. Supuestos provisionales

Opciones de decisión: **mantener** · **ajustar** (anotar el cambio) · **retirar**.

| ID | Supuesto actual | Decisión | Cambio acordado |
|---|---|---|---|
| SP-01 | La declaración del usuario basta para demostrar que la vinculación no influyó en el precio | | |
| SP-02 | Los Incoterms del grupo D (DAP, DPU, DDP) se tratan como CIF: no se suman flete ni seguro y se restan los no integrables desglosados | | |
| SP-03 | Los intereses por financiamiento se restan solo si vienen desglosados y pactados por escrito | | |
| SP-04 | El tipo de cambio lo captura el usuario; SEVA no consulta fuentes externas | | |

## 3. Casos de prueba solicitados

Cada caso se guarda anonimizado en `data/casos/` con el formato de `data/casos/README.md` y `"fuente": "experto"`.

| # | Descripción breve | Incoterm | Método esperado | Recibido |
|---|---|---|---|---|
| 1 | | | | ☐ |
| 2 | | | | ☐ |
| 3 | | | | ☐ |
| 4 | | | | ☐ |
| 5 | | | | ☐ |

## 4. Acuerdos y pendientes

| # | Acuerdo o pendiente | Responsable | Fecha |
|---|---|---|---|
| 1 | | | |
