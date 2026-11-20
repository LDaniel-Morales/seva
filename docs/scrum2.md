# Plan Scrum 2 · SEVA · Nuevo diseño

Extensión de [`docs/scrum.md`](scrum.md). Este plan cubre el cambio de la interfaz al sistema de diseño **"Sistema de diseño SEVA"** y las funciones nuevas que trae su prototipo. Las convenciones de ramas, commits, PR y estimación del plan inicial (§2 y §3) siguen vigentes; aquí solo se anota lo que cambia.

| Dato | Valor |
|---|---|
| Duración | 4 sprints de 1 semana (S5 a S8) |
| Fechas | **Jueves 19/11/2026**: S5 a S8 se hacen como bloques consecutivos el mismo día (P1), antes del S4 del plan inicial y de la entrega del 30/11 |
| Equipo | Las mismas 2 líneas de trabajo: **Persona A** (API, base de conocimiento y vistas de consulta) · **Persona B** (sistema de diseño y asistente) |
| Validación | Experto aduanero: valida los textos de ayuda nuevos (E9-T53) |
| Fuente | `Sistema de diseño SEVA/` (fuera del repositorio): `readme.md`, `tokens/`, `components/`, `ui_kits/app/` y `SEVA Prototipo v2.dc.html` |
| Ramas | `feat/new-desing` (sprint 5) · desde el sprint 6, una rama por sprint: `feat/sprint-6`, `feat/sprint-7`… creadas desde `dev` |

Objetivo del rediseño: **SEVA adopta el sistema de diseño institucional (encabezado oscuro, asistente de una pregunta a la vez, resultado con fundamento enlazado a la ley) y suma folio, bitácora, exportación a PDF, visor de la Ley Aduanera y una vista que explica la base de reglas, sin mover la lógica de valoración fuera del YAML.**

| Épica | Nombre | Puntos |
|---|---|---|
| E7 | Fundación del nuevo diseño | 19 |
| E8 | Estructura, acceso y menú por rol | 9 |
| E9 | Asistente de valoración | 34 |
| E10 | Resultado y conclusión | 11 |
| E11 | Consulta de valoraciones | 16 |
| E12 | Administración de usuarios | 5 |
| E13 | Marco legal y base de reglas | 15 |
| E14 | Cierre del rediseño | 7 |
| | **Total** | **116** |

---

## 1. Alcance

### 1.1 Entra

- Tokens completos del sistema de diseño: paleta, semánticos, JetBrains Mono, escalas, radios, sombras y transiciones.
- Componentes del kit llevados a Vue: botones, tarjetas (normal, destacada, oscura, cita), eyebrow, píldora, campos, alertas, tabla, pestañas, diálogo, panel lateral y aviso temporal.
- Layout nuevo: encabezado oscuro con logotipo, lateral con secciones, migas de pan y cierre de sesión con confirmación.
- Asistente de 3 pasos (Datos de la operación → Aplicabilidad → Resultado) con una pregunta a la vez, columna de respuestas editable y ayuda "¿Qué significa esto?".
- Datos de la operación nuevos: folio, RFC del importador, fracción arancelaria, descripción de la mercancía y fecha de entrada.
- Conclusión explícita de la valoración ("Guardar valoración"), exportación a PDF y bitácora de eventos.
- Mis valoraciones, Historial general con búsqueda y filtros, detalle con pestañas.
- Marco legal: visor del PDF de la Ley Aduanera con búsqueda y artículos clave, enlazado desde las explicaciones.
- Base de reglas: explicación de cómo decide SEVA, en cuatro pestañas.

### 1.2 Queda fuera

- Todo lo de `CLAUDE.md` §10 (métodos 2 a 6 sin cálculo, tipo de cambio automático, IGI/IVA, integración real con FacturIA, despliegue).
- Modo oscuro: los tokens existen (`[data-theme="dark"]`) pero el prototipo no tiene selector → backlog C07.
- Diseño para móvil: el prototipo fija `min-width:1280px` → se garantiza escritorio desde 1024 px (ver D6).
- Las plantillas de diapositivas del kit (`slides/`): sirven a E6-T36 (exposición) del plan inicial, no a este plan.
- Validar la fracción arancelaria contra la TIGIE: solo se valida el formato.

---

## 2. Supuestos a confirmar

| ID | Supuesto | Se confirma con |
|---|---|---|
| SD-01 | ~~`SEVA Prototipo v2.dc.html` es la versión vigente~~. **Corregido en el sprint 6:** la referencia es `SEVA Prototipo.dc.html` (pregunta con "Recorrido" a la derecha, pasos con barra, resultado con explicación y desglose); del v2 se conservan las funciones que el plan ya incluía | Product Owner |
| SD-02 | Los logotipos de `assets/` son oficiales, aunque `readme.md` dice que no existe logotipo | Product Owner (P7) |
| SD-03 | `LAduaArticulos.pdf` es el texto vigente de la Ley Aduanera que se mostrará en Marco legal | Experto aduanero |
| SD-04 | Los textos de ayuda del prototipo (`SIMPLE`) son un borrador; el experto los revisa antes de darlos por buenos | Experto aduanero |
| SD-05 | Se mantiene el equipo de 2 líneas de trabajo y la capacidad de 3 pts por persona por día | Equipo |

Los supuestos SP-01 a SP-04 de la base de conocimiento no cambian con este plan.

---

## 3. Inventario del prototipo

Lo que define `SEVA Prototipo v2.dc.html` y el kit, con su regla de negocio y la tarjeta que lo cubre.

| Pantalla o pieza | Qué muestra | Reglas de negocio | Tarjeta |
|---|---|---|---|
| Login | Logotipo, usuario, contraseña con "Mostrar/Ocultar", "Verificando…", error genérico | Usuario inactivo no entra; error único "Usuario o contraseña incorrectos." | E8-T45 |
| Layout | Encabezado oscuro 64 px, lateral 240 px con nombre y rol, secciones "Consulta", insignias con conteos, migas de pan, pie "Prototipo académico" | Cerrar sesión pide confirmación | E8-T43, E8-T44 |
| Menú por rol | Agente: Nueva valoración, Mis valoraciones. Admin: Historial general, Usuarios. Ambos: Marco legal, Base de reglas | Admin entra a Historial general; agente a Nueva valoración | E8-T44 |
| Paso 1 · Datos de la operación | Folio `SEVA-2026-NNNN`, RFC, fracción, descripción, precio con moneda, Incoterm con ayuda, fecha de entrada, tipo de cambio (DOF) | RFC de 12 o 13 caracteres; fracción `0000.00.00` + NICO opcional; precio > 0; tipo de cambio > 0; "Guardar borrador" | E9-T47, E9-T48 |
| Paso 2 · Aplicabilidad | Una pregunta a la vez: "Pregunta n de m", fase, cita del artículo, ayuda, Sí/No, "Pregunta anterior" | F0–F5 en orden; si un filtro falla, transición "El valor de transacción no aplica…" y cascada M2 → M3 → inversión 4↔5 → M4/M5 → M6 | E9-T50 |
| Vinculación (F4) | Lista de los 8 supuestos del art. 68 + "Ninguno" | "Ninguno" excluye a los demás; con al menos un supuesto se pregunta si influyó en el precio | E9-T52 |
| Columna "Respuestas" | Respuestas agrupadas por fase; las que descartan en rojo | Al cambiar una respuesta se borran las posteriores | E9-T49, E9-T51 |
| Revisión | "SEVA determina el método n" + "Ver resultado" | Se puede corregir antes de ver el resultado | E9-T51 |
| "¿Qué significa esto?" | Panel lateral con explicación simple, ejemplo y enlace al artículo | — | E9-T53, E9-T54 |
| Paso 3 · Resultado | Método, píldora "Aplica" o "Método sugerido", valor en aduana MXN, explicación con artículos enlazados, desglose con incrementables plegables | Método 2–6: "SEVA sugiere el método… no se calcula"; método 6 muestra lo que no puede usarse como base (art. 78) | E10-T57 |
| Guardar valoración | Diálogo "se guardará como concluida y ya no podrá modificarse" | Una valoración concluida es inmutable | E10-T56 |
| Descargar PDF | Botón "Descargar PDF" / "Generando PDF…" | — | E10-T58 |
| Mis valoraciones | Tabla folio, fecha, importador, mercancía, método, valor, estado; búsqueda por folio, RFC o mercancía | Solo las propias | E11-T61 |
| Historial general | Búsqueda, filtros por agente, método (incluye "Pendiente"), estado, desde, hasta; "Mostrando n de m"; "Limpiar filtros" | Solo admin; solo lectura | E11-T62 |
| Detalle | Folio, estado, "Solo lectura", método, valor; pestañas Resumen, Respuestas, Cálculo, Bitácora | Bitácora solo para admin; "Continuar valoración" solo en borradores propios | E11-T63 |
| Usuarios | Tabla con nombre, correo, usuario, rol, estado, número de valoraciones; "Sesión actual"; panel "Nuevo usuario" | No se desactiva a sí mismo; desactivar pide confirmación y conserva sus valoraciones | E12-T64, E12-T65 |
| Marco legal | Visor PDF con página, zoom, ajustar, descarga, búsqueda en el texto y artículos clave (64–78) | Buscar "64" o "art. 64" salta al artículo | E13-T66, E13-T67 |
| Base de reglas | Pestañas Cómo decide, Método 1, Métodos 2 a 6, Cálculo (fórmula y tabla de Incoterm) | Fórmula: (precio + incrementables − no integrables) × tipo de cambio | E13-T68, E13-T69 |

**Reglas visuales del kit** (`readme.md`): un solo acento por pantalla; menta solo sobre fondo oscuro; `#047857` para texto pequeño; citas legales en monoespaciada (`Art. 67 fr. I`); cifras es-MX con moneda ISO al final y tipo de cambio a 4 decimales; trato de usted; sin emoji ni signos de exclamación; transiciones de 120–200 ms; foco con anillo esmeralda de 3 px; íconos solo en menús y en controles de solo ícono (`ui_kits/app/index.html:9-14`).

---

## 4. Decisiones de arquitectura

| ID | Decisión | Motivo |
|---|---|---|
| D1 | El kit (React) se reescribe como componentes Vue en `front/src/components/`; no se agrega React | El front es Vue 3; el kit es referencia visual, no dependencia |
| D2 | Tokens en `front/src/assets/styles/tokens.css` con los nombres del kit (`--seva-*`, `--bg-*`, `--fg-*`) | Mantener una correspondencia uno a uno con la fuente facilita revisar diferencias |
| D3 | Fuentes por Google Fonts y Phosphor por npm (`@phosphor-icons/web`) en lugar de CDN | Versión fija en `package-lock.json` y sin dependencia de unpkg en la demo |
| D4 | El front no evalúa reglas: preguntas, fases, explicación, notas y desglose vienen de la API | `CLAUDE.md` §4: toda la lógica vive en el YAML. El `evaluate()` del prototipo es solo simulación (H3) |
| D5 | La ayuda "¿Qué significa esto?" se guarda en el catálogo de hechos del YAML (campo `ayuda`) | Es contenido legal que debe validar el experto y versionarse con la base |
| D6 | Diseño de escritorio desde 1024 px de ancho; sin vista móvil | El prototipo se diseñó a 1440 px; el uso es en oficina |
| D7 | El PDF del dictamen se genera con una vista imprimible y `window.print()` | Sin dependencias nuevas; el navegador ya produce PDF |
| D8 | El visor de la ley usa `pdfjs-dist` y el PDF vive en `front/public/ley/` | El prototipo ya usa pdf.js; servirlo localmente evita CDN |
| D9 | El folio `SEVA-AAAA-NNNN` se calcula en el back a partir del año de creación y un consecutivo anual | Debe ser único y estable; no puede depender del navegador |
| D10 | La bitácora es una tabla `eventos_analisis` que escriben los servicios, no el front | Debe registrar lo que pasó de verdad, con hora del servidor |
| D11 | El contrato de entrada sube a `version_contrato` 1.1: los datos de la operación van en un bloque `operacion` aparte de `factura` | FacturIA solo llena `factura`; RFC, fracción y descripción no son hechos del motor |

---

## 5. Hallazgos del prototipo que no se copian

Ubicaciones relativas a `Sistema de diseño SEVA/`. `v2` = `SEVA Prototipo v2.dc.html`.

| # | Hallazgo | Ubicación | Qué se hace |
|---|---|---|---|
| H1 | Credenciales de demostración fijas (`demo2026`) y bloque "Accesos de demostración" en el login | `v2:59-69`, `v2:1072`, `v2:1423` | No se copia: `CLAUDE.md` §8.2 prohíbe credenciales fijas |
| H2 | "Restablecer datos de demostración" y base simulada en `localStorage` | `v2:69`, `v2:890`, `v2:1076` | No se copia; los datos vienen de la API |
| H3 | Motor de reglas escrito en JavaScript (`evaluate`, `reasons`, `explSegs`) | `v2:954-1013` | No se copia (D4) |
| H4 | Incrementables inventados por Incoterm con montos fijos (flete 1,450, seguro 125…) y sin preguntas de Capa 2 | `v2:882-888` | SEVA sigue preguntando los montos (hechos C2); se muestran en la fase "Cálculo" del paso 2 (E9-T55) |
| H5 | F1, F2 y F3 juntan en una sola pregunta la existencia y el tipo o la cuantificación | `v2:859-866` (`Q`) | Se muestran las preguntas del YAML; del prototipo solo se toma el tono y la ayuda |
| H6 | Faltan campos del contrato: fecha de factura, partidas, embalaje facturado y origen preferencial; monedas sin `otra`; Incoterms sin FAS ni CPT | `v2:164-186` | Se conservan: el caso Air Power necesita el embalaje y el origen preferencial |
| H7 | Fecha de valoración fija `'15/10/2026'` y bitácora con horas inventadas | `v2:1112`, `v2:1048-1056` | Fechas reales del servidor (D10) |
| H8 | "Descargar PDF" solo muestra un aviso | `v2:1158` | Se implementa en E10-T58 |
| H9 | El desglose siempre muestra no integrables en 0 | `v2:1333` | Se usa el desglose del motor |
| H10 | Las prohibiciones del art. 78 están escritas en el front | `v2:1329` | Ya son una nota de la regla del método 6 (`knowledge/base_conocimiento.yaml:694`); se muestran las notas del motor |
| H11 | El nombre del importador se deduce buscando el RFC en valoraciones anteriores | `v2:1109` | No se captura el nombre; ver P5 |
| H12 | El admin no tiene "Nueva valoración" y su detalle es de solo lectura | `v2:1258` | Contradice `CLAUDE.md` §8 ("todo lo del aduanero"); ver P2 |
| H13 | No existe panel de inicio | Todo el prototipo | Es requisito (`CLAUDE.md` §8.6); ver P3 |
| H14 | Login con "Usuario" en vez de correo | `v2:39`, `v2:824` | Ver P4 |
| H15 | `min-width:1280px` y `viewport width=1440` | `v2:11`, `v2:19` | D6 |
| H16 | `readme.md` dice "No existe logotipo… No dibujar isotipos", pero el login usa `assets/seva-logotipo.png` | `readme.md` §Marca, `v2:34` | SD-02 / P7 |
| H17 | El kit carga Phosphor `regular/fill/bold`; el prototipo usa `light` | `tokens/icons.css`, `v2:14` | Se usa `regular` y `bold` (D3); P7 |

---

## 6. Preguntas para el Product Owner

Cada pregunta trae un criterio por defecto para no bloquear el trabajo. Si no hay respuesta al iniciar la tarjeta afectada, se aplica el criterio.

| # | Pregunta | Criterio por defecto | Afecta |
|---|---|---|---|
| P1 | ¿El rediseño debe estar listo para la exposición del 30/11? | **Respondida (19/11): sí.** El rediseño completo se hace el 19/11; la ruta corta (§8) queda como plan de respaldo | Calendario |
| P2 | ¿El admin puede crear valoraciones, como dice `CLAUDE.md`, o solo consulta, como en el prototipo? | Se respeta `CLAUDE.md`: el admin ve "Nueva valoración" además de Historial general y Usuarios | E8-T44, E11-T63 |
| P3 | ¿Se conserva el panel de inicio, que el prototipo no tiene? | **Respondida (19/11): sí, como pide `CLAUDE.md` §8.6.** El admin aterriza en Historial general y el agente en Inicio | E8-T44, E8-T46 |
| P4 | ¿El inicio de sesión es con usuario o con correo? | Con correo, como hoy; el campo "Usuario" del prototipo no se agrega | E8-T45, E12-T64 |
| P5 | ¿Se captura el nombre del importador? | No; la columna "Importador" muestra el RFC | E9-T47, E11-T61 |
| P6 | ¿"Guardar valoración" es el único momento en que la valoración queda concluida? | **Respondida (19/11): sí.** Aunque el motor ya tenga resultado, sigue en `borrador` hasta que el usuario la guarda | E10-T56 |
| P7 | ¿Los logotipos de `assets/` son oficiales y se usan íconos solo en menús? | Sí a ambos | E7-T39, E8-T43 |
| P8 | ¿El texto del rol en pantalla es "Agente de aduana"? | Sí; en el back el rol sigue siendo `aduanero` | E8-T43, E12-T65 |
| P9 | ¿Se agrega el PDF de la Ley Aduanera (2 MB) al repositorio? | Sí, en `front/public/ley/`; es texto público | E13-T66 |

---

## 7. Convenciones que cambian

- **Rama:** una por sprint (`feat/sprint-6`, `feat/sprint-7`…) creada desde `dev`, con un commit por tarjeta y un PR hacia `dev` al cerrar el sprint. El sprint 5 se trabajó en `feat/new-desing`.
- **Alcances nuevos de commit:** `diseno` (tokens y componentes base), `asistente`, `marco-legal`, `reglas`, `bitacora`.
- **Estados de la valoración en pantalla:** `borrador` → "Borrador", `completo` → "Concluida".

### 7.1 Definición de listo (DoR)

La del plan inicial, más: la pantalla de la tarjeta está en el prototipo o en el kit, o la tarjeta dice explícitamente en qué se aparta (con su hallazgo o pregunta).

### 7.2 Definición de terminado (DoD)

1. Todos los criterios de la tarjeta están marcados.
2. Pasan lint, pruebas y build del servicio modificado: `pytest` y `ruff check .` en `back/`; `npm run test`, `npm run lint` y `npm run build` en `front/`.
3. Si se tocó el YAML: se regeneró el Anexo C y pasan las pruebas del motor.
4. Ninguna lógica de valoración quedó en el front ni codificada a mano en el back.
5. La pantalla se revisó en el navegador a 1024 px y a 1440 px contra el prototipo.
6. Colores con contraste AA, foco visible y uso con teclado.
7. No se suben secretos, `.env`, bases de datos ni datos reales.
8. PR abierto hacia `dev`, listo para revisión.

---

## 8. Capacidad y sprints

| Sprint | Fechas | Días | Capacidad (A + B) | Planificado A | Planificado B |
|---|---|---|---|---|---|
| S5 | 19/11 · bloque 1 | 5 | 30 | 15 | 16 |
| S6 | 19/11 · bloque 2 | 5 | 30 | 14 | 19 |
| S7 | 20/11 · bloque 3 | 5 | 30 | 12 ✓ | 18 ✓ |
| S8 | 20/11 · bloque 4 | 5 | 30 | 11 ✓ | 11 ✓ |
| | | | **120** | **52** | **59** |

### Sprint 5 · Fundación visual y contrato
**Objetivo:** el front usa los tokens y componentes del nuevo diseño dentro del layout nuevo; la API ya acepta los datos de la operación, el folio, las correcciones y la conclusión explícita.
A: E7-T42 · E9-T47 · E9-T49 · E9-T53 · E10-T56 — B: E7-T38 · E7-T39 · E7-T40 · E7-T41 · E8-T43
**Demo por rol:** agente y admin ven el layout nuevo con su nombre y rol y cierran sesión con confirmación. Por API, un agente crea una valoración con folio, corrige una respuesta y la concluye.

### Sprint 6 · Acceso y asistente
**Objetivo:** login y menú por rol nuevos; el agente captura los datos de la operación y responde la Capa 1 pregunta por pregunta.
A: E11-T59 · E11-T60 · E12-T64 · E13-T68 · E13-T66 — B: E7-T73 · E8-T44 · E8-T45 · E9-T48 · E9-T50
**Demo por rol:** agente: login → paso 1 con folio → preguntas F0–F5 con la transición a la cascada. Admin: login → aterriza en Historial general. Ambos abren la Ley Aduanera en Marco legal.

### Sprint 7 · Asistente completo y resultado
**Objetivo:** el asistente cubre vinculación, ayuda, Capa 2 y resultado; agente y admin consultan sus listas.
A: E13-T67 · E11-T61 · E11-T62 · E12-T65 — B: E9-T74 · E9-T51 · E9-T52 · E9-T54 · E9-T55 · E10-T57
**Demo por rol:** agente: caso Air Power de punta a punta con sus partidas capturadas a mano, corrige una respuesta desde la columna, abre "¿Qué significa esto?", salta al art. 64 y guarda la valoración. Admin: filtra el historial general y crea un usuario desde el panel lateral.

### Sprint 8 · Consulta, PDF y cierre
**Objetivo:** detalle con pestañas y bitácora, dictamen en PDF, base de reglas y panel de inicio; el recorrido completo pasa en pruebas.
A: E13-T69 · E10-T58 · E14-T70 — B: E11-T63 · E8-T46 · E14-T71 · E14-T72
**Demo por rol:** agente: continúa un borrador desde su detalle y descarga el PDF. Admin: revisa la bitácora de una valoración. Ambos recorren las cuatro pestañas de Base de reglas.

**Ruta crítica:** E7-T38 → E7-T40 → E9-T48 → E9-T50 → E9-T51 → E10-T57 → E11-T63 → E14-T70, en paralelo con E9-T47 → E9-T49 → E10-T56.

**Ruta corta de respaldo** (si el día no alcanza, 37 pts): E7-T38 · E7-T39 · E7-T40 · E7-T41 · E8-T43 · E8-T44 · E8-T45 · E9-T48 · E9-T50 · E9-T52 · E10-T57, con el contrato actual (sin folio ni datos de la operación nuevos) y conclusión automática como hoy.

---

## 9. Épicas, historias y tarjetas

### E7 · Fundación del nuevo diseño (14 pts)

**H7.1** Como equipo, quiero los tokens y componentes del sistema de diseño en Vue, para construir cada pantalla igual que el prototipo sin repetir estilos.

#### E7-T38 · Actualizar los tokens del sistema de diseño
`(2 pts)` · Persona B · S5 · Must · Rama `feat/new-desing`
- [x] `tokens.css` con la paleta completa (`--seva-forest-*`, `--seva-emerald-*`, `--seva-mint-*`, neutros) y los alias semánticos de `tokens/colors.css`
- [x] Colores semánticos de éxito, advertencia, error e información (fondo, borde, texto e ícono)
- [x] JetBrains Mono junto a Space Grotesk y DM Sans; escala de texto de la app (64/40/28/20/16/14/12)
- [x] Espaciado de 4 px, radios (8/12/16/24/999), `--shadow-card`, `--shadow-raised`, `--focus-ring` y transiciones
- [x] Las vistas actuales siguen funcionando con los tokens nuevos
- [ ] DoD cumplida (al fusionar el PR)

#### E7-T39 · Agregar íconos y logotipos
`(1 pt)` · Persona B · S5 · Must · Depende de P7 · Rama `feat/new-desing`
- [x] `@phosphor-icons/web` por npm con los estilos `light` (menú, como el prototipo) y `bold` (botones)
- [x] `seva-logo.png`, `seva-logo-light.png` y `seva-logotipo.png` en `front/src/assets/marca/`
- [x] Componente `SevaIcon` con texto alternativo o `aria-hidden`
- [ ] DoD cumplida (al fusionar el PR)

#### E7-T40 · Adaptar los componentes base al nuevo diseño
`(5 pts)` · Persona B · S5 · Must · Depende de E7-T38 · Rama `feat/new-desing`
- [x] `BaseButton`: variantes primario, secundario y fantasma; tamaños `sm`/`md`/`lg`; hover, press de 1 px, foco y deshabilitado según `readme.md`
- [x] `BaseCard` con variantes destacada (tinte menta), oscura (verde bosque) y cita (barra esmeralda de 5 px)
- [x] `EyebrowLabel` con viñeta `•` y línea opcional; `BasePill` sólida, suave y de contorno
- [x] Campos (`BaseField`, `BaseInput`, `BaseSelect`) con borde de error `#B04141` y ayuda o error debajo; `BaseCurrencyInput` con selector de moneda; la fecha usa `BaseInput type="date"` en monoespaciada
- [x] `BaseAlert` con los cuatro tonos, título accionable y texto
- [x] Pruebas de los componentes actualizadas
- [ ] DoD cumplida (al fusionar el PR)

#### E7-T41 · Crear los componentes de interacción
`(5 pts)` · Persona B · S5 · Must · Depende de E7-T40 · Rama `feat/new-desing`
- [x] `BaseDialog` de confirmación (título, texto, Cancelar y acción; acción destructiva en rojo) que cierra con Esc y devuelve el foco
- [x] `BaseToast` que desaparece a los 3 s y se anuncia con `aria-live`
- [x] `BaseDrawer` lateral de 420 px con fondo oscurecido
- [x] `BaseTabs` con subrayado esmeralda y navegación con flechas
- [x] `DataTable` con encabezado en mayúsculas, fila clicable y estado vacío
- [x] Pruebas por componente
- [ ] DoD cumplida (al fusionar el PR)

#### E7-T42 · Publicar el plan Scrum del rediseño
`(1 pt)` · Persona A · S5 · Must · Rama `feat/new-desing`
- [x] Crear `docs/scrum2.md` (este documento)
- [ ] Respuestas del PO a P1–P9 anotadas en §6 (P1 y P6 respondidas)
- [ ] DoD cumplida (al fusionar el PR)

#### E7-T73 · Depurar el diseño para que sea tan mínimo como el prototipo
`(5 pts)` · Persona B · S6 · Must · Depende de E8-T43 · Rama `feat/sprint-6`

Surge de la revisión del PO del sprint 5: la interfaz quedó saturada de cajas redondeadas, sombras, encabezados y textos que el prototipo no tiene.
- [x] Sin títulos ni eyebrows que repitan lo que ya dicen las migas o el menú (por ejemplo "Inicio" + "INICIO" + "Hola, …")
- [x] Íconos solo en el menú lateral y en los submenús (pestañas); ninguno en botones, avisos ni contenido
- [x] Sin sombras en tarjetas y tablas; borde fino de 1 px y menos cajas: contenido sobre la página separado por líneas
- [x] Sin pies de página: ni "Prototipo académico…" en el lateral ni la versión de la base en Inicio
- [x] Lateral como el prototipo: menú principal, "Consulta" en tipo oración y gris, íconos `light`
- [x] Resultado y reglas aplicadas en submenús (pestañas) en lugar de tarjetas apiladas
- [ ] DoD cumplida (al fusionar el PR)

---

### E8 · Estructura, acceso y menú por rol (9 pts)

**H8.1** Como usuario, quiero entrar y moverme por SEVA con el nuevo diseño, viendo solo lo que mi rol permite.

#### E8-T43 · Construir el layout nuevo
`(3 pts)` · Persona B · S5 · Must · Depende de E7-T40, E7-T41 · Rama `feat/new-desing`
- [x] Encabezado oscuro de 64 px con logotipo y "Sistema Experto de Valoración Aduanera"
- [x] Lateral de 240 px con nombre, rol ("Agente de aduana" o "Administrador"), sección "Consulta" y pie "Prototipo académico, Ley Aduanera vigente 2026"
- [x] Migas de pan por vista (Nueva valoración / paso actual; Historial / folio)
- [x] "Cerrar sesión" con diálogo de confirmación
- [x] Contenido a 880 px máximo (1160 px en Marco legal y Base de reglas)
- [ ] DoD cumplida (al fusionar el PR)

#### E8-T44 · Ordenar el menú y la ruta inicial por rol
`(2 pts)` · Persona B · S6 · Must · Depende de E8-T43, P2, P3 · Rama `feat/new-desing`
- [x] Agente: Inicio, Nueva valoración, Mis valoraciones; admin: Historial general, Usuarios (y Nueva valoración si P2 lo confirma); ambos: Marco legal, Base de reglas
- [x] ~~Insignias con el número de valoraciones~~: el prototipo de referencia no las tiene; se omiten
- [x] Al iniciar sesión: admin → Historial general; agente → Inicio
- [x] Guardas de ruta actualizadas con sus pruebas
- [ ] DoD cumplida (al fusionar el PR)

#### E8-T45 · Rediseñar el login
`(2 pts)` · Persona B · S6 · Must · Depende de E7-T40, P4 · Rama `feat/new-desing`
- [x] Tarjeta centrada de 420 px con logotipo y subtítulo
- [x] "Mostrar/Ocultar" contraseña con `aria-label`
- [x] Botón "Verificando…" mientras responde la API; error "Usuario o contraseña incorrectos." sin decir cuál falló
- [x] Sin accesos de demostración ni restablecer datos (H1, H2)
- [ ] DoD cumplida (al fusionar el PR)

#### E8-T46 · Pasar el panel de inicio al nuevo diseño
`(2 pts)` · Persona B · S8 · **Should** · Depende de E7-T40, P3 · Rama `feat/new-desing`
- [x] Cifras, distribución por método y últimos análisis con los componentes nuevos; se retiran los alias de tokens anteriores al rediseño (`--color-*`, `--espacio-*`, `--radio-*`), que ya nadie usa
- [x] Últimos análisis muestran folio y abren el detalle (E11-T63)
- [ ] DoD cumplida (al fusionar el PR)

---

### E9 · Asistente de valoración (34 pts)

**H9.1** Como agente, quiero capturar los datos de la operación con folio, para identificar cada valoración.
**H9.2** Como agente, quiero responder una pregunta a la vez y corregir cualquier respuesta, para llegar al método sin perderme.
**H9.3** Como agente, quiero una explicación sencilla de cada pregunta, para responder sin conocer la ley de memoria.

#### E9-T47 · Agregar los datos de la operación y el folio al análisis
`(5 pts)` · Persona A · S5 · Must · Depende de P5 · Rama `feat/new-desing`
- [x] Bloque `operacion` en la entrada: `rfc_importador`, `fraccion_arancelaria`, `descripcion_mercancia`, `fecha_entrada` (opcional) (D11)
- [x] Validación: RFC `^[A-ZÑ&]{3,4}\d{6}[A-Z0-9]{3}$`; fracción `0000.00.00` con NICO opcional; descripción no vacía
- [x] `version_contrato` 1.1; el contrato 1.0 se sigue aceptando
- [x] Columna `folio` única con formato `SEVA-AAAA-NNNN` y consecutivo por año (D9); aparece en lectura y en el historial
- [x] `tipo_cambio` se puede enviar desde el paso 1 como respuesta (SP-04)
- [x] `docs/contrato-facturia.md` actualizado
- [x] Pruebas de validación, folio consecutivo y compatibilidad con 1.0
- [ ] DoD cumplida (al fusionar el PR)

#### E9-T48 · Construir el paso 1 · Datos de la operación
`(5 pts)` · Persona B · S6 · Must · Depende de E7-T40, E9-T47 · Rama `feat/new-desing`
- [x] Indicador de 3 pasos: Datos de la operación → Aplicabilidad → Resultado
- [x] Folio visible en el encabezado desde que se guarda (la API lo asigna al crear la valoración)
- [x] Campos: RFC, fracción, descripción, precio con moneda, Incoterm, fecha de entrada, tipo de cambio (DOF), más los campos del contrato que el prototipo omite: fecha de factura, embalaje facturado y origen preferencial (H6). Las partidas se agregan en E9-T74
- [x] Ayuda bajo el Incoterm según su grupo (E, F, C, D como CIF por SP-02)
- [x] Mensajes de error del prototipo; montos como texto decimal
- [x] "Guardar borrador" y "Continuar"
- [ ] DoD cumplida (al fusionar el PR)

#### E9-T49 · Permitir corregir respuestas de un borrador
`(3 pts)` · Persona A · S5 · Must · Depende de E9-T47 · Rama `feat/new-desing`
- [x] `PATCH /analisis/{id}` acepta cambiar una respuesta ya dada
- [x] Al cambiarla se descartan las respuestas que se pidieron después de ella y el motor se vuelve a ejecutar
- [x] La salida indica en qué orden se hicieron las preguntas (para la columna "Respuestas")
- [x] Pruebas: corregir F1 de "no" a "sí" lleva a la cascada y borra las respuestas de Capa 2
- [ ] DoD cumplida (al fusionar el PR)

#### E9-T50 · Mostrar las preguntas una a la vez
`(5 pts)` · Persona B · S6 · Must · Depende de E9-T48 · Rama `feat/new-desing`
- [x] Tarjeta con "Pregunta n de m", fase (Método 1 · Valor de transacción / Métodos 2 a 6 / Cálculo), cita en monoespaciada, ayuda y botones Sí/No
- [x] La pregunta sale de las preguntas pendientes de la API; el front no decide el orden (D4)
- [x] "Evaluando reglas…" mientras responde la API
- [x] Transición "El valor de transacción no aplica. Se evaluarán los métodos 2 a 6 en orden" al descartarse el método 1
- [x] "Pregunta anterior" y "Guardar borrador" (en el encabezado; cada respuesta ya queda guardada)
- [x] Columna "Recorrido" con los filtros y su estado, como el prototipo (se adelanta de E9-T51)
- [ ] DoD cumplida (al fusionar el PR)

#### E9-T51 · Agregar la columna de respuestas y la revisión
`(3 pts)` · Persona B · S7 · Must · Depende de E9-T49, E9-T50 · Rama `feat/new-desing`
- [x] Pantalla "Respuestas registradas" al terminar la aplicabilidad: filtro, pregunta, respuesta, artículo y "Cambiar"; la respuesta que descarta, en rojo (la columna lateral ya es el "Recorrido" de E9-T50)
- [x] "Cambiar" abre la respuesta para corregirla (E9-T49) y regresa a la revisión
- [x] "Con estas respuestas, SEVA determina el método n…" y "Ver resultado" (o "Continuar con el cálculo" si falta la Capa 2)
- [ ] DoD cumplida (al fusionar el PR)

#### E9-T52 · Capturar los supuestos de vinculación
`(2 pts)` · Persona B · S7 · Must · Depende de E9-T50 · Rama `feat/new-desing`
- [x] Lista de los 8 supuestos del art. 68 (I a VIII) + "Ninguno", que excluye a los demás
- [x] Mensaje bajo la lista: cuántos supuestos se marcaron y qué sigue
- [x] Envía `vinculacion_supuestos` con los valores del catálogo (Ninguno = lista vacía)
- [x] Pregunta de F4 sin la nota técnica "(selección múltiple; vacío si ninguno)"; la base sube a 0.1.3 y se regenera el Anexo C
- [ ] DoD cumplida (al fusionar el PR)

#### E9-T53 · Agregar la ayuda de cada pregunta a la base de conocimiento
`(3 pts)` · Persona A · S5 · Must · Rama `feat/new-desing`
- [x] Campo `ayuda` en los hechos con `fuente: usuario`: `simple`, `ejemplo` (opcional) y `articulo`
- [x] Borrador de textos a partir de `SIMPLE` del prototipo (`v2:873`), marcado para revisión del experto (SD-04)
- [x] `generar_anexo_c.py` valida el campo y lo incluye en el Anexo C (C.3.1); `meta.version` sube a `0.1.2` (la `0.2.0` queda para E5-T29)
- [x] Las preguntas pendientes devuelven la ayuda
- [x] Anexo C regenerado y pruebas del motor en verde
- [ ] DoD cumplida (al fusionar el PR)

#### E9-T54 · Mostrar "¿Qué significa esto?"
`(2 pts)` · Persona B · S7 · Must · Depende de E9-T53, E7-T41 · Rama `feat/new-desing`
- [x] Panel lateral con la pregunta, la explicación simple, el ejemplo y el artículo
- [x] "Ver artículo en Marco legal" abre el visor en ese artículo (E13-T67); no aparece si la cita no es de la Ley Aduanera (p. ej. tipo de cambio, art. 20 CFF)
- [ ] DoD cumplida (al fusionar el PR)

#### E9-T55 · Mostrar las preguntas de Capa 2 en el nuevo estilo
`(3 pts)` · Persona B · S7 · Must · Depende de E9-T50 · Rama `feat/new-desing`
- [x] Preguntas de montos en la fase "Cálculo" del paso 2 (H4), agrupadas en Incrementables (art. 65) y No integrables (art. 66) según el artículo de su ayuda, con "¿Qué significa esto?" por concepto
- [x] Monto en la moneda de la factura; vacío cuenta como 0. Se retira `PreguntasForm`, que ya no se usa
- [x] Ayuda por Incoterm de qué gastos de transporte ya incluye el precio
- [ ] DoD cumplida (al fusionar el PR)

#### E9-T74 · Capturar las partidas a mano
`(3 pts)` · Persona B · S7 · Must · Depende de E9-T48 · Rama `feat/sprint-7`
Agregada por el PO al inicio del sprint 7: la captura manual no debe depender de FacturIA, que puede no terminarse o extraer mal los datos.
- [x] Tabla de partidas en el paso 1 con los campos del contrato: descripción, cantidad, precio unitario, importe y origen; agregar, editar y quitar
- [x] Importe sugerido (cantidad × precio unitario) y suma calculados con texto decimal; aviso si la suma no coincide con el precio pagado (no bloquea)
- [x] Las partidas que lleguen en la entrada (FacturIA) se muestran en la misma tabla y se pueden corregir
- [x] Se envían en `factura.partidas` del contrato 1.1, sin cambiar el esquema
- [ ] DoD cumplida (al fusionar el PR) (al fusionar el PR)

---

### E10 · Resultado y conclusión (11 pts)

**H10.1** Como agente, quiero ver el método, el valor y su fundamento, y guardar la valoración cuando esté seguro.

#### E10-T56 · Concluir la valoración de forma explícita
`(3 pts)` · Persona A · S5 · Must · Depende de P6 · Rama `feat/new-desing`
- [x] `POST /analisis/{id}/concluir`: solo el dueño, solo si el motor ya no tiene preguntas pendientes
- [x] Hasta concluirse, la valoración sigue en `borrador` aunque tenga resultado
- [x] Una valoración concluida no se modifica (409)
- [x] Ajustar `CLAUDE.md` §8.4 y §8.7 a esta regla (archivo local, no se versiona)
- [x] Pruebas
- [ ] DoD cumplida (al fusionar el PR)

#### E10-T57 · Construir la pantalla de resultado
`(5 pts)` · Persona B · S7 · Must · Depende de E10-T56, E9-T51 · Rama `feat/new-desing`
- [x] "Método aplicable" (método 1) o "Método sugerido" (2 a 6) y fundamento, como texto y sin píldora para seguir la depuración de E7-T73
- [x] Valor en aduana en MXN destacado; "Sin cálculo" en los métodos 2 a 6
- [x] Cada cita de la Ley Aduanera (explicación, cálculo, notas y fundamento del método) enlaza a Marco legal
- [x] Desglose: precio, incrementables plegables, no integrables, subtotal, tipo de cambio y total, a partir del desglose del motor (H9)
- [x] Método 6: lista de lo que no puede usarse como base, tomada de las notas del motor (H10)
- [x] "Revisar respuestas" y "Guardar valoración" con diálogo de confirmación. "Descargar PDF" pasa a E10-T58, que es donde se genera el PDF
- [x] Componente reutilizable en el detalle
- [ ] DoD cumplida (al fusionar el PR)

#### E10-T58 · Exportar el dictamen a PDF
`(3 pts)` · Persona A · S8 · **Should** · Depende de E10-T57 · Rama `feat/new-desing`
- [x] Botón "Descargar PDF" en el resultado y en el detalle (viene de E10-T57): abre `/analisis/{id}/dictamen?imprimir=1` en otra pestaña
- [x] Vista imprimible con folio, datos de la operación, método, explicación, desglose, notas y versión de la base (D7)
- [x] Hoja de estilos `@media print` sin menú ni botones
- [x] Nombre sugerido del archivo: folio (título de la página)
- [x] Pasa C06 del backlog del plan inicial a esta tarjeta
- [ ] DoD cumplida (al fusionar el PR)

---

### E11 · Consulta de valoraciones (16 pts)

**H11.1** Como agente, quiero buscar mis valoraciones y retomar borradores.
**H11.2** Como admin, quiero filtrar las valoraciones de todos y ver quién hizo qué y cuándo.

#### E11-T59 · Buscar valoraciones por texto
`(2 pts)` · Persona A · S6 · Must · Depende de E9-T47 · Rama `feat/new-desing`
- [x] Parámetro `q` en `GET /analisis` que busca en folio, RFC y descripción de la mercancía
- [x] El resumen incluye folio, RFC, descripción y nombre del agente
- [x] Filtro de método acepta "pendiente" (sin método)
- [x] Pruebas
- [ ] DoD cumplida (al fusionar el PR)

#### E11-T60 · Registrar la bitácora de cada valoración
`(3 pts)` · Persona A · S6 · **Should** · Depende de E10-T56 · Rama `feat/new-desing`
- [x] Modelo `eventos_analisis`: análisis, usuario (o "SEVA"), evento, medio y fecha del servidor (D10)
- [x] Eventos: creó, capturó datos, respondió, corrigió, SEVA determinó el método, SEVA calculó el valor, guardó borrador, concluyó
- [x] `GET /analisis/{id}/bitacora` solo para admin (403 para agentes)
- [x] Pruebas
- [ ] DoD cumplida (al fusionar el PR)

#### E11-T61 · Construir Mis valoraciones
`(3 pts)` · Persona A · S7 · Must · Depende de E11-T59, E7-T41 · Rama `feat/new-desing`
- [x] Tabla: folio, fecha, importador (RFC según P5), mercancía, método ("Pendiente" si no hay), valor en aduana, estado
- [x] Búsqueda por folio, RFC o mercancía (en la URL); subtítulo "n valoraciones registradas"
- [x] Estado vacío "No hay valoraciones que coincidan con la búsqueda"
- [x] Botón "Nueva valoración"; clic en la fila abre el detalle
- [ ] DoD cumplida (al fusionar el PR)

#### E11-T62 · Construir el Historial general
`(3 pts)` · Persona A · S7 · Must · Depende de E11-T59, E7-T41 · Rama `feat/new-desing`
- [x] Filtros: buscar, agente, método (1–6 y Pendiente), estado (Concluida, Borrador), desde y hasta, "Limpiar"
- [x] Columna "Agente" y texto "Mostrando n de m valoraciones"
- [x] Estado vacío con "Limpiar filtros"
- [x] Filtros en la URL y paginación, como hoy; se aplican al cambiar, sin botón "Filtrar". Comparte tabla y lógica con Mis valoraciones (un solo commit para E11-T61 y E11-T62)
- [ ] DoD cumplida (al fusionar el PR)

#### E11-T63 · Rediseñar el detalle de la valoración
`(5 pts)` · Persona B · S8 · Must · Depende de E10-T57, E11-T60 · Rama `feat/new-desing`
- [x] Encabezado: folio, píldora de estado, "Solo lectura" cuando no es el dueño, método, mercancía y valor
- [x] "Continuar valoración" en borradores propios
- [x] Pestaña Resumen: datos de la operación, explicación y notas del caso
- [x] Pestaña Respuestas: filtro, pregunta, respuesta y artículo, con la que descarta en rojo
- [x] Pestaña Cálculo: tabla de conceptos o "Sin cálculo" con su motivo
- [x] Pestaña Bitácora (solo admin): cuándo, quién, qué y cómo
- [x] El detalle vive en `/analisis/{id}` y el asistente pasa a `/analisis/{id}/continuar`; una valoración concluida que se abra en el asistente regresa a su detalle, y al guardarla se abre el detalle. El desglose del cálculo y la lista de respuestas se comparten con el asistente
- [ ] DoD cumplida (al fusionar el PR)

---

### E12 · Administración de usuarios (5 pts)

**H12.1** Como admin, quiero ver cuántas valoraciones tiene cada usuario y darlos de alta desde un panel lateral.

#### E12-T64 · Ampliar la API de usuarios
`(2 pts)` · Persona A · S6 · Must · Depende de P4 · Rama `feat/new-desing`
- [x] `GET /usuarios` devuelve el número de valoraciones de cada uno
- [x] ~~Si P4 cambia a usuario~~: P4 se mantiene con correo; no aplica
- [x] Pruebas
- [ ] DoD cumplida (al fusionar el PR)

#### E12-T65 · Rediseñar la gestión de usuarios
`(3 pts)` · Persona A · S7 · Must · Depende de E12-T64, E7-T41 · Rama `feat/new-desing`
- [x] Tabla: nombre y correo, rol, estado, valoraciones ("No aplica" para admin) y acción. El rol se sigue cambiando desde la tabla (CLAUDE.md §8.3), con un selector discreto
- [x] "Sesión actual" en lugar de la acción para el propio usuario
- [x] Desactivar con diálogo "ya no podrá iniciar sesión. Sus valoraciones se conservan."; activar sin diálogo; aviso temporal en ambos
- [x] Panel lateral "Nuevo usuario": nombre, correo, rol (Agente de aduana / Administrador) y contraseña temporal de 8 caracteres o más
- [ ] DoD cumplida (al fusionar el PR)

---

### E13 · Marco legal y base de reglas (15 pts)

**H13.1** Como agente, quiero leer el artículo que fundamenta cada conclusión sin salir de SEVA.
**H13.2** Como agente o evaluador, quiero entender cómo decide SEVA, para confiar en su resultado.

#### E13-T66 · Construir el visor de la Ley Aduanera
`(5 pts)` · Persona A · S6 · Must · Depende de P9 · Rama `feat/new-desing`
- [x] `pdfjs-dist` y el PDF en `front/public/ley/` (D8)
- [x] Página anterior/siguiente, número de página editable, acercar, alejar y ajustar (en E13-T67 pasan a íconos, como la v2)
- [x] "Descargar PDF"
- [x] Mensajes "Cargando la Ley Aduanera…" y "No se pudo cargar el PDF."
- [ ] DoD cumplida (al fusionar el PR)

#### E13-T67 · Buscar en la ley y abrir un artículo por enlace
`(3 pts)` · Persona A · S7 · Must · Depende de E13-T66 · Rama `feat/new-desing`
- [x] Vista igual a "Marco legal" de `SEVA Prototipo v2.dc.html` (`v2:610-664`), por decisión del PO en el sprint 7: columna izquierda con "Buscar en la ley" y "Artículos clave", controles con íconos (anterior, siguiente, −, +, ajustar al ancho), "Descargar PDF" con ícono y etiqueta del artículo en curso. Es la única vista con íconos fuera de los menús
- [x] Índice de artículos detectado en el texto del PDF; lista de artículos clave 64, 65, 66, 67, 68, 71, 72, 73, 74, 77 y 78 con su página
- [x] Búsqueda sin acentos; "64" o "art. 64" salta al artículo; resultados con fragmento y página
- [x] Ruta `/marco-legal?art=64`; si en la página empiezan varios artículos, se marca el que se pidió (la explicación y la ayuda la usan en E10-T57 y E9-T54)
- [ ] DoD cumplida

#### E13-T68 · Exponer el catálogo de preguntas para consulta
`(2 pts)` · Persona A · S6 · Must · Depende de E9-T53 · Rama `feat/new-desing`
- [x] `GET /conocimiento/preguntas`: hechos de usuario por módulo con pregunta, ayuda y fundamento
- [x] Pruebas
- [ ] DoD cumplida (al fusionar el PR)

#### E13-T69 · Construir la vista Base de reglas
`(5 pts)` · Persona A · S8 · **Should** · Depende de E13-T68, E7-T41 · Rama `feat/new-desing`
- [x] Pestaña Cómo decide: qué es el valor en aduana, las dos capas y el orden de los seis métodos
- [x] Pestaña Método 1: tabla de filtros (pregunta, ayuda, fundamento y reglas del filtro) desde la API. En lugar de "descarta si" se listan las reglas del filtro con su nombre, para no repetir en el front la lógica del YAML
- [x] Pestaña Métodos 2 a 6: pregunta clave de cada método y la inversión 4 ↔ 5
- [x] Pestaña Cálculo: fórmula y tabla de flete y seguro por Incoterm (SP-02)
- [x] Artículos enlazados a Marco legal
- [ ] DoD cumplida (al fusionar el PR)

---

### E14 · Cierre del rediseño (7 pts)

**H14.1** Como equipo, quiero el rediseño probado y documentado, para fusionarlo en `dev` sin regresiones.

#### E14-T70 · Probar de punta a punta el caso de referencia en el nuevo diseño
`(3 pts)` · Persona A · S8 · Must · Depende de E11-T63 · Rama `feat/new-desing`
- [x] Login → paso 1 Air Power → F0–F5 favorables → Capa 2 → resultado método 1 sin volver a sumar el embalaje y con la nota de origen preferencial → guardar → aparece concluida en Mis valoraciones
- [x] Un caso que cae en la cascada y concluye método 2
- [x] Sustituye a E4-T33 del plan inicial, que no se hizo. Se prueba por la API con el motor y la base reales (`back/tests/test_recorrido_completo.py`), contestando como el asistente: la primera pregunta pendiente, una a la vez. No se agrega Playwright para no descargar navegadores; el recorrido en la interfaz se revisó a mano en el navegador
- [ ] DoD cumplida (al fusionar el PR)

#### E14-T71 · Revisar accesibilidad y contraste
`(2 pts)` · Persona B · S8 · Must · Rama `feat/new-desing`
- [x] Contraste AA en texto, píldoras y alertas (`#047857` para texto pequeño). Medido: texto secundario 7.2:1, `--fg-3` 4.5:1 o más, esmeralda 700 5.2:1 o más, píldoras y avisos 7:1 o más; `#059669` solo en bordes (3.8:1) y `#94a3b8` solo en controles desactivados
- [x] Todo el asistente se usa con teclado; diálogos y paneles atrapan y devuelven el foco. Ajustes: el foco pasa a la pregunta nueva al contestar, el folio de las tablas es un enlace (la fila deja de ser una parada de tabulación sin nombre), anillo de foco en el número de página del visor y enlace "Saltar al contenido"
- [ ] DoD cumplida (al fusionar el PR)

#### E14-T72 · Actualizar la documentación del proyecto
`(2 pts)` · Persona B · S8 · Must · Rama `feat/new-desing`
- [x] README con lo que hace SEVA y capturas del nuevo diseño (`docs/capturas/`)
- [x] `CLAUDE.md` §6 (sistema de diseño) y §8 (vistas y endpoints nuevos). Es local y no se versiona
- [x] Avisar a E6-T35 (manual de usuario) qué capturas cambian: nota en su tarjeta de `docs/scrum.md`
- [ ] DoD cumplida (al fusionar el PR)

---

## 10. Backlog fuera del alcance (Could)

Continúa la numeración del plan inicial.

| ID | Tarjeta | Pts | Nota |
|---|---|---|---|
| C07 | Selector de modo oscuro | 3 | Los tokens `[data-theme="dark"]` ya existen |
| C08 | Vista para móvil | 5 | El prototipo solo define escritorio (H15) |
| C09 | Nombre del importador en un catálogo propio | 3 | Si P5 cambia |
| C10 | Validar la fracción arancelaria contra la TIGIE | 5 | Fuera del objetivo de investigación |

---

## 11. Riesgos

| # | Riesgo | Mitigación |
|---|---|---|
| R1 | El rediseño (108 pts) no cabe antes de la entrega del 30/11: el S4 ya está reservado para estabilizar y para los entregables | P1 respondida: se hace el 19/11 por bloques en el orden de la ruta crítica; si el tiempo no alcanza, se cierra con la ruta corta (37 pts) y el resto pasa al backlog |
| R2 | Cambiar la conclusión a explícita (P6) altera los estados que ya usan el historial, el panel y las pruebas | E10-T56 entra en el S5 con sus pruebas; el front se adapta en el mismo sprint |
| R3 | El experto no revisa a tiempo los textos de ayuda | Se publican marcados como borrador (SD-04); no bloquean el asistente |
| R4 | El PDF de la ley cambia de formato y el índice de artículos no se detecta | La búsqueda por texto sigue funcionando; la lista de artículos clave muestra la página solo si la encontró |
| R5 | Las pruebas actuales del front se rompen con los componentes nuevos | Se actualizan en cada tarjeta, no al final; E14-T70 cubre el recorrido completo |
| R6 | Copiar por error lógica o datos simulados del prototipo | Los hallazgos H1–H17 se revisan en cada PR; la DoD prohíbe lógica de valoración en el front |

---

## 12. Seguimiento

| Sprint | Estado | Puntos hechos | Notas de la retrospectiva |
|---|---|---|---|
| S5 | Terminado, en revisión (PR hacia `dev`) | 31 / 31 | E7-T38 a E7-T39 entraron en el PR #7; el resto va en el PR del sprint. Base de conocimiento 0.1.2. La ayuda de las preguntas espera revisión del experto. Revisado en el navegador: layout a 1440 y 1024 px, cierre de sesión y "Guardar valoración" |
| S6 | Terminado, en revisión (PR hacia `dev`) | 33 / 33 | Revisión del PO al inicio: se agregó E7-T73 para depurar el diseño (sin eyebrows, íconos fuera de menús, sombras ni pies de página; resultado en submenús). La referencia pasa a `SEVA Prototipo.dc.html` (SD-01). La columna "Recorrido" se adelantó de E9-T51. Base de conocimiento sin cambios (0.1.2) |
| S7 | Terminado, en revisión (PR hacia `dev`) | 30 / 30 | Revisión del PO al inicio: Marco legal se copia tal cual de la v2 (íconos en sus controles) y se agrega E9-T74 para capturar las partidas a mano. E11-T61 y E11-T62 van en un solo commit porque comparten la tabla. "Descargar PDF" pasa de E10-T57 a E10-T58. La pregunta de F4 pierde su nota técnica: la base sube a 0.1.3 y se regenera el Anexo C. Revisado en el navegador: Marco legal (búsqueda y `?art=`), partidas, F4, "¿Qué significa esto?", revisión, Capa 2 y resultado del caso Air Power (127,491.00 MXN), Mis valoraciones, Historial general y Usuarios |
| S8 | Terminado, en revisión (PR hacia `dev`) | 22 / 22 | El detalle pasa a `/analisis/{id}` y el asistente a `/analisis/{id}/continuar`. El PDF es una vista imprimible con `window.print()` (D7), sin dependencias nuevas. La prueba de punta a punta va por la API con el motor real (sustituye a E4-T33); no se agregó Playwright para no descargar navegadores. Se retiraron los alias de tokens anteriores al rediseño. Revisado en el navegador: detalle y bitácora, dictamen, Base de reglas, Inicio y el asistente con teclado. Base de conocimiento sin cambios (0.1.3) |
