# Plan Scrum · SEVA (Sistema Experto de Valoración Aduanera)

| Dato | Valor |
|---|---|
| Duración | Sprint 0 corto + 4 sprints de 1 semana |
| Fechas | jueves 29/10/2026 → viernes 27/11/2026 · entrega final **lunes 30/11/2026** |
| Equipo | 2 líneas de trabajo: **Persona A** (motor, base de conocimiento y API de análisis) · **Persona B** (autenticación, usuarios e interfaz) |
| Validación | Experto aduanero (stakeholder): valida reglas, supuestos y casos de prueba |
| Tablero | Depósitos `Backlog` → `TO DO` → `In progress` → `Done` |
| Flujo de ramas | `main` estable · `dev` integración · una rama por tarea creada desde `dev` |

Objetivo del proyecto: **SEVA sugiere el método de valoración aduanera con su fundamento legal y, cuando aplica el valor de transacción, calcula el valor en aduana; con usuarios, historial y una interfaz tipo asistente, lista para la entrega y exposición del 30/11.**

| Épica | Nombre | Puntos |
|---|---|---|
| E0 | Fundación del monorepo | 12 |
| E1 | Motor de inferencia | 27 |
| E2 | Usuarios y autenticación (API) | 10 |
| E3 | Análisis de valoración (API) | 13 |
| E4 | Interfaz (front) | 31 |
| E5 | Validación de la base de conocimiento | 5 |
| E6 | Entregables académicos y release | 13 |
| | **Total** | **111** |

---

## 1. Estado del repositorio (29/10/2026)

| Elemento | Estado |
|---|---|
| `knowledge/base_conocimiento.yaml` | v0.1.0 · 45 reglas (C1: 13, CM: 11, C2: 21) · 50 hechos · 4 supuestos SP-01 a SP-04 |
| `knowledge/generar_anexo_c.py` | Funciona; regenera el Anexo C idéntico al versionado |
| `knowledge/anexo-c.md` | Existe, pero CLAUDE.md espera `docs/anexos/anexo-c.md` → se corrige en E0-T01 |
| `docs/arbol-decision-seva.md` | Árbol de decisión completo; la sección 8 tiene 7 preguntas abiertas para el experto → E5-T15 |
| `back/`, `front/`, `data/casos/` | No existen todavía → E0 |
| `.gitignore` | Solo ignora `CLAUDE.md`; falta `*.db`, `.env`, `.venv`, `node_modules`, etc. → E0-T01 |
| Pruebas, linters, CI | No existen → E0 |

**Riesgos principales**

| # | Riesgo | Mitigación |
|---|---|---|
| R1 | El experto tarda en validar y cambia reglas al final | Sesión de validación en el Sprint 1 (E5-T15); los supuestos SP-01 a SP-04 se mantienen hasta que se indique lo contrario |
| R2 | El front se bloquea esperando la API | El contrato (E3-T19) es la primera tarea del Sprint 2; el front trabaja contra ese contrato con datos simulados mientras E3-T20 se termina |
| R3 | Lunes 16/11 es día feriado (Revolución Mexicana) | El Sprint 3 es de 4 días y tiene menos carga |
| R4 | Poco tiempo para el documento y la exposición | El Sprint 4 se reserva para estabilizar y para los entregables |

---

## 2. Convenciones de trabajo

### 2.1 Ramas

- `main`: estable. Solo recibe PR desde `dev` al cierre de cada sprint.
- `dev`: integración. Todas las ramas de tarea salen de aquí y regresan aquí por PR.
- Rama de tarea: `<tipo>/e#-t##-<tema-corto>`. Ejemplos:
  - `feat/e1-t07-cargar-base`
  - `fix/e3-t20-inmutabilidad`
  - `docs/e6-t34-documento`
- Si varias tareas de una misma historia se hacen juntas: `feat/e1-t07-t09`.

### 2.2 Commits (Conventional Commits en español)

Formato: `tipo(alcance): descripción en tercera persona, en minúsculas y sin punto final`.

| Tipo | Uso |
|---|---|
| `feat` | Funcionalidad nueva |
| `fix` | Corrección de un error |
| `test` | Pruebas nuevas o corregidas |
| `docs` | Documentación, anexos, plan Scrum |
| `refactor` | Cambio interno sin cambiar el comportamiento |
| `style` | Estilos visuales o formato, sin lógica |
| `chore` | Configuración, dependencias, andamiaje |
| `ci` | Integración continua |

Alcances: `back`, `front`, `motor`, `conocimiento`, `auth`, `usuarios`, `analisis`, `estadisticas`, `scrum`, `ci`, `docs`.

Ejemplos:

```text
feat(motor): agrega encadenamiento hacia adelante con disparo único por regla
test(motor): agrega el caso de referencia Air Power → Italcer
feat(auth): agrega login con JWT y hash Argon2
fix(front): corrige validación del formulario de factura
docs(conocimiento): regenera el anexo C con la base v0.2.0
chore(back): agrega andamiaje de FastAPI con uv, Ruff y pytest
```

Reglas:
- Un commit = un cambio coherente. Una tarea suele tener de 2 a 5 commits.
- Sin `Co-Authored-By`, `Generated with` ni referencias a herramientas o colaboradores (ver CLAUDE.md).
- No se suben `.env`, `*.db`, credenciales ni facturas reales sin anonimizar.

### 2.3 Pull requests

- Uno por tarea (o por historia si se agruparon tareas), hacia `dev`.
- Título con el mismo formato que un commit; por ejemplo: `feat(motor): encadenamiento hacia adelante y traza`.
- Descripción: tarea (`E1-T10`), qué cambia, cómo probarlo y pendientes.
- Al cierre de cada sprint: PR `dev` → `main` con el resumen del incremento.

### 2.4 Definición de listo (DoR)

Una tarjeta entra al sprint si tiene historia (Como… quiero… para…), criterios de aceptación, estimación de 8 pts o menos y dependencias resueltas o simuladas.

### 2.5 Definición de terminado (DoD)

1. Todos los criterios de la tarjeta están marcados.
2. Pasan las pruebas y el linter del servicio modificado: `pytest` y `ruff check .` en `back/`; `npm run test` y `npm run lint` en `front/`.
3. Si se tocó el YAML: se regeneró el Anexo C y pasan las pruebas del motor.
4. Ninguna lógica de valoración quedó codificada a mano en el backend.
5. PR revisado y fusionado en `dev`.

---

## 3. Capacidad y estimación

| Puntos | Esfuerzo aproximado |
|---|---|
| 1 | menos de 2 h |
| 2 | medio día |
| 3 | 1 día |
| 5 | 2 días |
| 8 | 3 a 4 días. Es el máximo: si una tarea pasa de aquí, se divide |

- Capacidad: 3 pts por persona por día hábil.
- Prioridades: **Must** (dentro del sprint, no se recorta) · **Should** (dentro del sprint, es lo primero que se recorta) · **Could** (backlog, fuera del alcance de la entrega).
- Formato de tarjeta: `[E#-T##] (N pts) Verbo + objeto`.

| Sprint | Fechas | Días | Capacidad (A + B) | Planificado A | Planificado B |
|---|---|---|---|---|---|
| S0 | jue 29/10 → vie 30/10 | 2 | 12 | 6 | 6 |
| S1 | lun 02/11 → vie 06/11 | 5 | 30 | 14 | 12 |
| S2 | lun 09/11 → vie 13/11 | 5 | 30 | 16 | 16 |
| S3 | mar 17/11 → vie 20/11 | 4 | 24 | 13 | 12 |
| S4 | lun 23/11 → vie 27/11 | 5 | 30 | 7 + estabilización | 9 + estabilización |
| | | | **126** | **56** | **55** |

**Ceremonias:** planning el lunes a primera hora (30 min) · daily de 10 min · review y retrospectiva el viernes (45 min) · PR `dev` → `main` después de la review.

---

## 4. Objetivo y contenido de cada sprint

### Sprint 0 · Fundación (29/10 → 30/10)
**Objetivo:** monorepo con `back/` y `front/` andamiados, linters y pruebas corriendo en vacío.
E0-T01 · E0-T02 · E0-T03 · E0-T04 · E0-T05 · E0-T06

### Sprint 1 · Motor y acceso (02/11 → 06/11)
**Objetivo:** el motor carga la base y encadena reglas; el usuario inicia sesión; el experto revisó las preguntas abiertas.
A: E1-T07 · E1-T08 · E1-T09 · E1-T10 — B: E2-T11 · E2-T12 · E2-T13 · E4-T23 · E5-T15

### Sprint 2 · Análisis de punta a punta (09/11 → 13/11)
**Objetivo:** un aduanero captura la factura, responde la Capa 1 y obtiene el método sugerido desde la interfaz.
A: E1-T16 · E1-T17 · E1-T18 · E3-T19 · E3-T20 — B: E2-T14 · E4-T24 · E4-T25 · E4-T26

### Sprint 3 · Resultado, historial y administración (17/11 → 20/11)
**Objetivo:** resultado con explicación y fundamento; historial, panel e interfaz de usuarios; base v0.2.0 validada.
A: E1-T21 · E3-T22 · E3-T28 · E5-T29 — B: E4-T27 · E4-T30 · E4-T31 · E4-T32

### Sprint 4 · Estabilización y entregables (23/11 → 27/11)
**Objetivo:** v1.0 en `main`, documento de investigación, manual y exposición listos.
A: E6-T34 · E6-T37 — B: E4-T33 · E6-T35 · E6-T36

**Ruta crítica:** E0-T02 → E1-T07 → E1-T10 → E1-T16 → E3-T20 → E4-T25 → E4-T27 → E6-T37, en paralelo con E0-T03 → E2-T12 → E4-T23 → E4-T24.

---

## 5. Épicas, historias y tarjetas

### E0 · Fundación del monorepo (12 pts)

**H0.1** Como equipo, quiero un monorepo con cada servicio aislado y sus herramientas de calidad, para trabajar en paralelo sin mezclar código.

#### E0-T01 · Reubicar el Anexo C y completar el `.gitignore`
`(1 pt)` · Persona A · S0 · Must · Rama `chore/e0-t01-estructura`
- [x] Mover `knowledge/anexo-c.md` a `docs/anexos/anexo-c.md` y regenerarlo con el comando de CLAUDE.md
- [x] `.gitignore`: `*.db`, `.env`, `.venv/`, `__pycache__/`, `node_modules/`, `dist/`, `.pytest_cache/`, `.ruff_cache/`
- [x] Crear `data/casos/` con un `README.md` que explique el formato de un caso
- [x] DoD cumplida

#### E0-T02 · Andamiar `back/` con FastAPI, uv, Ruff y pytest
`(3 pts)` · Persona A · S0 · Must · Rama `chore/e0-t02-back`
- [x] `pyproject.toml` con Python 3.12+, FastAPI, Pydantic v2, SQLAlchemy 2, PyYAML; dev: pytest, Ruff, httpx2
- [x] Estructura `app/{core,motor,models,schemas,api,services}` y `tests/`
- [x] `GET /health` con su prueba
- [x] Configuración por variables de entorno (`app/core/config.py`) y `.env.example`
- [x] `ruff check .` y `pytest` pasan
- [x] DoD cumplida

#### E0-T03 · Andamiar `front/` con Vue 3, Vite, Router, Pinia y Vitest
`(3 pts)` · Persona B · S0 · Must · Rama `chore/e0-t03-front`
- [x] Proyecto Vite + Vue 3 con Vue Router y Pinia
- [x] Estructura `src/{views,components,stores,router,api}`
- [x] Vitest, ESLint y Prettier configurados; scripts `dev`, `test`, `lint`
- [x] `VITE_API_URL` en `.env.example`
- [x] DoD cumplida

#### E0-T04 · Aplicar los tokens del sistema de diseño y el layout base
`(2 pts)` · Persona B · S0 · Must · Rama `style/e0-t04-diseno`
- [x] Variables CSS: `#064E3B`, `#059669`, `#34D399`, fondo `#F8FAFB`
- [x] Space Grotesk (títulos) y DM Sans (cuerpo)
- [x] Componentes base: tarjeta (borde fino, radio 16px), etiqueta eyebrow y botón
- [x] Layout con barra lateral y área de contenido
- [x] DoD cumplida

#### E0-T05 · Configurar CI para los PR hacia `dev`
`(2 pts)` · Persona A · S0 · **Should** · Rama `ci/e0-t05-github-actions`
- [x] Job `back`: instalar, `ruff check .`, `pytest`
- [x] Job `front`: `npm ci`, `npm run lint`, `npm run test`
- [x] Job `conocimiento`: ejecutar `generar_anexo_c.py` y fallar si el Anexo C quedó desactualizado
- [x] DoD cumplida

#### E0-T06 · Publicar el plan Scrum y las convenciones
`(1 pt)` · Persona B · S0 · Must · Rama `docs/plan-scrum`
- [x] Crear `docs/scrum.md` (este documento)
- [ ] Revisión del equipo en el primer planning
- [x] DoD cumplida

---

### E1 · Motor de inferencia (27 pts)

**H1.1** Como equipo, quiero que el motor lea toda la lógica del YAML, para cambiar reglas sin tocar código.
**H1.2** Como aduanero, quiero que el sistema me pregunte solo lo que falta, para avanzar paso a paso.
**H1.3** Como aduanero, quiero ver qué reglas se aplicaron y con qué fundamento, para confiar en la conclusión.

#### E1-T07 · Cargar y validar la base de conocimiento contra el catálogo de hechos
`(3 pts)` · Persona A · S1 · Must · Depende de E0-T02 · Rama `feat/e1-t07-cargar-base`
- [x] `motor/base.py`: carga el YAML al iniciar la app
- [x] Valida que cada hecho usado en `si`/`entonces` exista en el catálogo
- [x] Valida que cada regla tenga `fundamento` y `explicacion`, y que operadores y acciones sean válidos
- [x] Error claro si la base es inválida; la app no arranca
- [x] Pruebas con una base válida y con bases inválidas
- [x] DoD cumplida

#### E1-T08 · Evaluar los 10 operadores de condición
`(3 pts)` · Persona A · S1 · Must · Depende de E1-T07 · Rama `feat/e1-t08-operadores`
- [x] `eq`, `ne`, `in`, `gt`, `vacio`, `no_vacio`, `contiene`, `no_contiene`, `conocido`, `desconocido`
- [x] Comparaciones numéricas con `Decimal`, nunca `float`
- [x] Una condición sobre un hecho desconocido no falla: se reporta como faltante
- [x] Pruebas parametrizadas por operador
- [x] DoD cumplida

#### E1-T09 · Ejecutar las 7 acciones
`(3 pts)` · Persona A · S1 · Must · Depende de E1-T07 · Rama `feat/e1-t09-acciones`
- [x] `asignar`, `descartar_metodo`, `sugerir_metodo`, `sumar`, `restar`, `calcular`, `nota`
- [x] `sumar` y `restar` acumulan en incrementables y no integrables con su concepto
- [x] Pruebas por acción
- [x] DoD cumplida

#### E1-T10 · Encadenar hacia adelante con disparo único y traza
`(5 pts)` · Persona A · S1 · Must · Depende de E1-T08, E1-T09 · Rama `feat/e1-t10-encadenamiento`
- [x] Dispara la regla habilitada de mayor prioridad y vuelve a empezar hasta que ninguna esté habilitada
- [x] Cada regla se dispara una sola vez por análisis
- [x] Traza: reglas disparadas en orden, con explicación y fundamento
- [x] Terminación garantizada: cada regla se dispara una vez, así que hay a lo más tantas vueltas como reglas
- [x] Pruebas del orden de disparo y de la condición de paro
- [x] DoD cumplida

#### E1-T16 · Devolver preguntas pendientes cuando faltan hechos
`(3 pts)` · Persona A · S2 · Must · Depende de E1-T10 · Rama `feat/e1-t16-preguntas`
- [x] Lista de hechos faltantes con el texto de la pregunta del catálogo
- [x] Solo pregunta lo necesario para la siguiente regla (orden F0 → F5 → cascada → Capa 2)
- [x] Estado `borrador` si hay preguntas pendientes, `completo` si no
- [x] Pruebas: factura sin respuestas, respuestas parciales y completas
- [x] Corregir C1-FIN-01: concluye método 1 si `restriccion_existe`, `condicion_existe` o `reversion_existe` son verdaderos pero falta su detalle (tipo o cuantificable), o si hay vinculación y falta `vinculacion_influyo`
- [x] Corregir C2-PRE-01: usa `condicion_monto`, que solo se pregunta cuando hay condición; sin condición no se calcula el valor en aduana
- [x] DoD cumplida

#### E1-T17 · Ensamblar la salida del motor
`(2 pts)` · Persona A · S2 · Must · Depende de E1-T10 · Rama `feat/e1-t17-salida`
- [x] Método sugerido, métodos descartados y su motivo
- [x] Valor en aduana en moneda de la factura y en MXN (si aplica el método 1)
- [x] Desglose de incrementables y no integrables, notas, traza y versión de la base
- [x] DoD cumplida

#### E1-T18 · Aceptar el caso de referencia Air Power → Italcer
`(3 pts)` · Persona A · S2 · Must · Depende de E1-T16, E1-T17 · Rama `test/e1-t18-caso-referencia`
- [x] `data/casos/air-power-italcer.json` (factura n.º 583, 4,821.00 EUR, EXW Sassuolo; transporte y tipo de cambio simulados)
- [x] Concluye método 1 con F0–F5 favorables
- [x] Suma los gastos de transporte de EXW y **no** vuelve a sumar el embalaje de 100.00 EUR
- [x] Emite la nota de origen preferencial UE
- [x] DoD cumplida

#### E1-T21 · Cubrir los caminos del árbol con una batería de casos
`(5 pts)` · Persona A · S3 · Must · Depende de E1-T18 · Rama `test/e1-t21-bateria-casos`
- [x] Un caso por cada filtro F0–F5 que descarta el método 1
- [x] Cascada completa 2 → 6 y la inversión 4 ↔ 5 a petición del importador
- [x] Un caso por grupo de Incoterm (E, F, C, D según SP-02)
- [ ] Casos del experto si se recibieron (E5-T15): pendiente, la sesión no ha ocurrido
- [x] Prueba parametrizada que recorre `data/casos/` (adelantada en E1-T18)
- [ ] DoD cumplida (al fusionar el PR)

---

### E2 · Usuarios y autenticación · API (10 pts)

**H2.1** Como usuario, quiero iniciar sesión con correo y contraseña, para que mis análisis queden a mi nombre.
**H2.2** Como admin, quiero registrar y desactivar usuarios, para controlar quién usa el sistema.

#### E2-T11 · Crear los modelos `usuarios` y `analisis` y la sesión de SQLite
`(3 pts)` · Persona B · S1 · Must · Depende de E0-T02 · Rama `feat/e2-t11-modelos`
- [x] Modelos SQLAlchemy 2 con los campos mínimos de CLAUDE.md §8
- [x] Creación de tablas al arrancar; archivo `.db` fuera del control de versiones
- [x] Dependencia `get_db` y base de datos temporal para las pruebas
- [x] DoD cumplida

#### E2-T12 · Implementar login con JWT y hash Argon2
`(3 pts)` · Persona B · S1 · Must · Depende de E2-T11 · Rama `feat/e2-t12-auth`
- [x] `POST /auth/login` y `GET /auth/yo`
- [x] Hash Argon2 (o bcrypt); JWT de acceso con expiración configurable
- [x] Todas las rutas protegidas excepto `/auth/login` y `/health`
- [x] Un usuario desactivado no puede iniciar sesión
- [x] Dependencias `usuario_actual` y `requiere_rol("admin")`
- [x] DoD cumplida

#### E2-T13 · Crear el primer admin con un script de arranque
`(1 pt)` · Persona B · S1 · Must · Depende de E2-T12 · Rama `feat/e2-t13-crear-admin`
- [x] `python -m app.scripts.crear_admin` pide los datos por consola o variables de entorno
- [x] Sin credenciales fijas en el código
- [x] DoD cumplida

#### E2-T14 · Gestionar usuarios desde la API (admin)
`(3 pts)` · Persona B · S2 · Must · Depende de E2-T12 · Rama `feat/e2-t14-usuarios`
- [x] `GET /usuarios`, `POST /usuarios`, `PATCH /usuarios/{id}` (rol, activo, nombre)
- [x] Correo único; un aduanero recibe 403
- [x] No existe borrado de usuarios con análisis
- [x] DoD cumplida

---

### E3 · Análisis de valoración · API (13 pts)

**H3.1** Como aduanero, quiero crear un análisis y completarlo en varios pasos, para responder conforme avanzo.
**H3.2** Como aduanero, quiero consultar mi historial tal como se generó, para justificar decisiones pasadas.
**H3.3** Como FacturIA, quiero un contrato JSON versionado, para entregar los datos de la factura sin acoplarme a SEVA.

#### E3-T19 · Definir el contrato de entrada y salida del análisis
`(3 pts)` · Persona A · S2, primera tarea del sprint · Must · Rama `feat/e3-t19-contrato`
- [x] Esquema Pydantic con los hechos `fuente: factura` (`precio_total`, `moneda`, `fecha_factura`, `incoterm`, `partidas`, `embalaje_en_factura`, `origen_preferencial_declarado`)
- [x] Campo `version_contrato` y respuestas del usuario aparte de los datos de factura
- [x] Esquema de salida a partir de E1-T17
- [x] Ejemplo JSON en `docs/contrato-facturia.md`
- [x] DoD cumplida

#### E3-T20 · Crear y completar análisis con inmutabilidad
`(5 pts)` · Persona A · S2 · Must · Depende de E1-T16, E2-T12, E3-T19 · Rama `feat/e3-t20-analisis`
- [x] `POST /analisis`: guarda la entrada, ejecuta el motor y guarda el resultado y la versión de la base
- [x] `PATCH /analisis/{id}`: agrega respuestas a un borrador y vuelve a ejecutar el motor
- [x] Un análisis `completo` no se edita (409)
- [x] Solo el dueño (o admin) puede modificar su borrador
- [x] DoD cumplida

#### E3-T22 · Consultar el historial y el detalle con permisos por rol
`(3 pts)` · Persona A · S3 · Must · Depende de E3-T20 · Rama `feat/e3-t22-historial`
- [x] `GET /analisis` paginado, con filtros por fecha, método sugerido y estado
- [x] Aduanero: solo los suyos · admin: todos, con filtro por usuario
- [x] `GET /analisis/{id}` devuelve el resultado tal como se generó (adelantado en E3-T20)
- [ ] DoD cumplida (al fusionar el PR)

#### E3-T28 · Exponer estadísticas y versión de la base
`(2 pts)` · Persona A · S3 · Must · Depende de E3-T20 · Rama `feat/e3-t28-estadisticas`
- [x] `GET /estadisticas/resumen`: total, distribución por método y últimos análisis
- [x] `GET /conocimiento/version`
- [ ] DoD cumplida (al fusionar el PR)

---

### E4 · Interfaz (31 pts)

**H4.1** Como usuario, quiero entrar al sistema y ver solo lo que mi rol permite.
**H4.2** Como aduanero, quiero un asistente por capas, para llegar al método y al valor sin conocer la ley de memoria.
**H4.3** Como aduanero, quiero ver la explicación con su fundamento, para respaldar el pedimento.
**H4.4** Como admin, quiero gestionar usuarios desde la interfaz.

#### E4-T23 · Conectar el cliente API, la sesión y las guardas de ruta
`(3 pts)` · Persona B · S1 · Must · Depende de E0-T03 · Rama `feat/e4-t23-sesion`
- [x] `src/api/cliente.js` con el token en cada petición y cierre de sesión ante 401
- [x] Store `sesion` (usuario, rol, token)
- [x] Guardas: rutas privadas, solo-admin e invitado
- [x] Vista Login con mensajes de error en español
- [x] DoD cumplida

#### E4-T24 · Capturar los datos de la factura (paso 1 del asistente)
`(5 pts)` · Persona B · S2 · Must · Depende de E3-T19 · Rama `feat/e4-t24-factura`
- [x] Formulario según el contrato: precio, moneda, fecha, Incoterm, partidas, embalaje, origen preferencial
- [x] Validación de campos y montos como texto decimal
- [x] Tipo de cambio capturado por el usuario (SP-04)
- [x] Indicador de pasos: Factura → Capa 1 → Cascada → Capa 2 → Resultado
- [x] DoD cumplida

#### E4-T25 · Responder la Capa 1 y la cascada a partir de las preguntas pendientes
`(5 pts)` · Persona B · S2 · Must · Depende de E4-T24, E3-T20 · Rama `feat/e4-t25-capas`
- [x] Muestra las preguntas pendientes que devuelve la API, con su texto y fundamento
- [x] Envía respuestas con `PATCH /analisis/{id}` y continúa hasta `completo`
- [x] Permite retomar un borrador desde el historial (botón "Continuar" en E4-T30)
- [x] DoD cumplida

#### E4-T26 · Mostrar la Capa 2 en el asistente
`(3 pts)` · Persona B · S2 · Must · Depende de E4-T25 · Rama `feat/e4-t26-capa2`
- [x] Preguntas de incrementables y no integrables cuando aplica el método 1
- [x] Ayuda contextual por Incoterm
- [x] DoD cumplida

#### E4-T27 · Presentar el resultado con explicación, fundamento y traza
`(3 pts)` · Persona B · S3 · Must · Depende de E4-T25 · Rama `feat/e4-t27-resultado`
- [x] Tarjeta con el método sugerido y los métodos descartados con su motivo
- [x] Desglose del valor en aduana (moneda de la factura y MXN)
- [x] Notas y traza con artículo y fracción; versión de la base
- [x] Componente reutilizable para la vista de detalle
- [ ] DoD cumplida (al fusionar el PR)

#### E4-T30 · Construir el historial y el detalle de análisis
`(3 pts)` · Persona B · S3 · Must · Depende de E3-T22, E4-T27 · Rama `feat/e4-t30-historial`
- [x] Tabla paginada con filtros por fecha, método y estado; admin filtra por usuario
- [x] Detalle que reutiliza el componente de resultado
- [ ] DoD cumplida (al fusionar el PR)

#### E4-T31 · Construir el panel de inicio
`(3 pts)` · Persona B · S3 · Must · Depende de E3-T28 · Rama `feat/e4-t31-inicio`
- [x] Número de análisis, distribución por método sugerido y últimos análisis
- [x] Acceso directo a "Nuevo análisis"
- [ ] DoD cumplida (al fusionar el PR)

#### E4-T32 · Gestionar usuarios desde la interfaz (admin)
`(3 pts)` · Persona B · S3 · Must · Depende de E2-T14 · Rama `feat/e4-t32-usuarios`
- [x] Listar, crear, cambiar rol y desactivar o reactivar
- [x] Oculta el menú y bloquea la ruta para aduaneros
- [ ] DoD cumplida (al fusionar el PR)

#### E4-T33 · Probar de punta a punta el flujo del caso de referencia
`(3 pts)` · Persona B · S4 · **Should** · Rama `test/e4-t33-e2e`
- [ ] Login → nuevo análisis Air Power → resultado método 1 → aparece en el historial
- [ ] DoD cumplida

---

### E5 · Validación de la base de conocimiento (5 pts)

**H5.1** Como equipo de investigación, quiero que un experto valide las reglas, para que las conclusiones de SEVA sean defendibles.

#### E5-T15 · Validar con el experto las preguntas abiertas y los supuestos
`(2 pts)` · Persona B · S1 · Must · Rama `docs/e5-t15-validacion-experto`
- [ ] Sesión con las 7 preguntas de `docs/arbol-decision-seva.md` §8
- [ ] Decisión sobre cada supuesto SP-01 a SP-04 (se mantiene, se ajusta o se retira)
- [ ] Solicitar de 5 a 10 casos anonimizados (al menos uno que no sea método 1)
- [x] Guía y plantilla de minuta en `docs/validacion-experto.md`
- [ ] Minuta llenada y subida después de la sesión
- [ ] DoD cumplida

#### E5-T29 · Aplicar los ajustes validados a la base y publicar la v0.2.0
`(3 pts)` · Persona A · S3 · Must · **Bloqueada: espera la sesión con el experto (E5-T15)** · Depende de E5-T15, E1-T21 · Rama `feat/e5-t29-base-v020`
- [ ] Cambios en el YAML solo en lo que el experto validó
- [ ] `meta.version` a `0.2.0` y `estado` actualizado
- [ ] Regenerar el Anexo C y correr las pruebas del motor
- [ ] DoD cumplida

---

### E6 · Entregables académicos y release (13 pts)

**H6.1** Como equipo, quiero entregar el producto, el documento y la exposición el 30/11.

#### E6-T34 · Redactar el capítulo de desarrollo y resultados del documento
`(5 pts)` · Persona A · S4 · Must · Rama `docs/e6-t34-documento`
- [ ] Arquitectura, motor de inferencia y modelo de dos capas
- [ ] Resultados de la batería de casos y validación con el experto
- [ ] Anexos actualizados (incluye el Anexo C de la base final)
- [ ] DoD cumplida

#### E6-T35 · Escribir el manual de usuario
`(3 pts)` · Persona B · S4 · Must · Rama `docs/e6-t35-manual`
- [ ] Manual del aduanero: nuevo análisis, borradores, historial
- [ ] Manual del admin: usuarios y vista global
- [ ] Capturas de la interfaz final. Con el rediseño (`docs/scrum2.md`) cambian todas: login, inicio, asistente (paso 1 con partidas, una pregunta a la vez, revisión, Capa 2 y resultado), Mis valoraciones, Historial general, detalle con pestañas, dictamen en PDF, Usuarios, Marco legal y Base de reglas. Hay capturas de referencia en `docs/capturas/`
- [ ] DoD cumplida

#### E6-T36 · Preparar la exposición y el guion de demostración
`(3 pts)` · Persona B · S4 · Must · Rama `docs/e6-t36-exposicion`
- [ ] Presentación: problema, fundamento legal, solución, demo y resultados
- [ ] Guion de demo con el caso Air Power y un caso que caiga en la cascada
- [ ] Ensayo con tiempo medido
- [ ] DoD cumplida

#### E6-T37 · Publicar la versión 1.0
`(2 pts)` · Persona A · S4 · Must · Rama `chore/e6-t37-release`
- [ ] README con instalación y comandos verificados
- [ ] PR `dev` → `main` y etiqueta `v1.0.0`
- [ ] Revisión final: sin secretos, sin `.db` y sin facturas reales en el repositorio
- [ ] DoD cumplida

---

## 6. Backlog fuera del alcance (Could)

Estas tarjetas no tienen sprint. Corresponden a CLAUDE.md §10.

| ID | Tarjeta | Pts | Nota |
|---|---|---|---|
| C01 | Integrar FacturIA de forma real (consumir su JSON) | 5 | Hoy solo existe el contrato (E3-T19) |
| C02 | Consultar el tipo de cambio del DOF automáticamente | 3 | Requiere retirar SP-04 |
| C03 | Calcular el valor para los métodos 2 a 6 | 8+ | Se divide antes de planificarse |
| C04 | Clasificación arancelaria y cálculo de IGI/IVA | 8+ | Fuera del objetivo de investigación |
| C05 | Despliegue en un servidor | 3 | Después de la entrega |
| C06 | Exportar el resultado del análisis a PDF | 3 | Útil para anexar al expediente |

---

## 7. Seguimiento

| Sprint | Estado | Puntos hechos | Notas de la retrospectiva |
|---|---|---|---|
| S0 | Terminado (PR #1 y #2) | 12 / 12 | Primer CI en verde. Pendiente: revisión del plan por el equipo |
| S1 | Terminado (PR #3 y #4) | 24 / 26 | E5-T15 pasa al S2: espera la sesión con el experto (guía lista). Dos huecos en la base pasan a E1-T16 |
| S2 | Terminado (PR #5) | 32 / 32 | Base de conocimiento v0.1.1. E5-T15 sigue pendiente de la sesión con el experto. La verificación en el navegador se hará al final |
| S3 | En curso (`feat/sprint-3`) | 22 / 25 | E5-T29 (3 pts) bloqueada hasta la sesión con el experto (E5-T15). La batería tiene 23 casos simulados; faltan los del experto |
| S4 | Pendiente | — | |
