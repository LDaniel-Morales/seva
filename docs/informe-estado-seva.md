# Informe del estado del repositorio SEVA

**Propósito:** documentar el estado verificable del repositorio como insumo para el artículo de congreso «Sistema Experto de Valoración Aduanera (SEVA)».
**Fecha de la revisión:** 29/10/2026 · **Rama:** `dev` · **Commit:** `d12b01e` (fusión del PR #6).
**Alcance:** solo se reporta lo verificado en el código, la configuración, la documentación o en comandos ejecutados durante la revisión. Lo no verificado se marca como **NO VERIFICADO**; lo inexistente, como **NO IMPLEMENTADO**. Los scripts de medición se ejecutaron desde un directorio temporal fuera del repositorio y no se versionaron.

---

## 1. Estructura del repositorio

```
seva/
├── back/              API y motor de inferencia (Python, FastAPI)
│   ├── app/           api/ · core/ · models/ · motor/ · schemas/ · scripts/ · services/ · main.py
│   ├── tests/         pruebas pytest (incluye tests/motor/)
│   ├── pyproject.toml
│   └── .env.example
├── front/             Interfaz web (Vue 3 + Vite)
│   ├── src/           api/ · assets/ · components/ · router/ · stores/ · utils/ · views/
│   ├── package.json · package-lock.json
│   └── vite.config.js · vitest.config.js · eslint.config.js · .env.example
├── knowledge/         base_conocimiento.yaml (fuente única de las reglas) · generar_anexo_c.py
├── data/casos/        23 casos de prueba en JSON + README.md con el formato
├── docs/              arbol-decision-seva.md · contrato-facturia.md · scrum.md · validacion-experto.md · anexos/anexo-c.md
├── .github/workflows/ ci.yml (integración continua)
└── README.md
```

Archivos locales no versionados que existen en la copia revisada (ignorados por `.gitignore`): `back/.env`, `front/.env`, `back/seva.db` y `CLAUDE.md`.

| Carpeta | Propósito | Evidencia |
|---|---|---|
| `back/app/motor/` | Carga y validación de la base, normalización de hechos, evaluación de condiciones, acciones, encadenamiento, preguntas pendientes y salida | `back/app/motor/*.py` (9 módulos) |
| `back/app/api/` | Rutas REST: `/health`, `/auth`, `/analisis`, `/usuarios`, `/estadisticas`, `/conocimiento` | `back/app/api/*.py` |
| `back/app/models/` | Modelos SQLAlchemy `usuarios` y `analisis` | `back/app/models/usuario.py`, `analisis.py` |
| `front/src/views/` | Vistas: Login, Inicio, Nuevo análisis, Análisis (asistente y resultado), Historial, Usuarios | `front/src/router/index.js` |
| `knowledge/` | Base de conocimiento en YAML y generador del Anexo C | `knowledge/base_conocimiento.yaml` |

**Tamaño (líneas, comando `wc -l`):** código del backend 2,029; pruebas del backend 1,879; código del front 3,097; pruebas del front 1,326; base de conocimiento 965.

**Cómo se levanta** (README.md, verificado en esta sesión con los servicios corriendo en `localhost:8000` y `localhost:5173`):

```bash
# Backend
cd back
python -m venv .venv && .venv/bin/pip install -e ".[dev]"   # o: uv sync --extra dev
cp .env.example .env              # definir SEVA_JWT_SECRETO (mínimo 32 caracteres)
python -m app.scripts.crear_admin # crea el primer administrador
uvicorn app.main:app --reload     # http://localhost:8000/docs

# Frontend
cd front
npm install
npm run dev                       # http://localhost:5173
```

---

## 2. Stack tecnológico

| Capa | Tecnología | Versión declarada | Versión instalada en la revisión |
|---|---|---|---|
| Lenguaje backend | Python | `>=3.12` (`back/pyproject.toml`) | 3.14.8 (CI usa 3.12, `.github/workflows/ci.yml`) |
| API | FastAPI | `>=0.115` | 0.162.0 (Starlette 1.10.0) |
| Servidor ASGI | Uvicorn | `>=0.32` | 0.54.0 |
| Validación | Pydantic / pydantic-settings | `>=2.9` / `>=2.6` | 2.14.1 / 2.16.2 |
| ORM y base de datos | SQLAlchemy sobre SQLite | `>=2.0` | 2.1.6 |
| Base de conocimiento | PyYAML | `>=6.0` | 6.0.3 |
| Contraseñas | argon2-cffi (Argon2) | `>=25.1` | 25.1.0 |
| Tokens | PyJWT (HS256) | `>=2.10` | 2.15.1 |
| Pruebas y calidad (back) | pytest · Ruff · httpx2 | `>=8.3` · `>=0.8` · `>=2.16` | 9.2.0 · 0.17.3 · 2.16.0 |
| Lenguaje frontend | JavaScript (Node) | `^22.18.0 \|\| >=24.12.0` (`front/package.json`) | Node 26.13.0 (CI usa 24) |
| Framework web | Vue · Vue Router · Pinia | `^3.5.42` · `^5.3.1` · `^4.0.3` | 3.5.44 · 5.4.0 · 4.1.0 |
| Empaquetado | Vite | `^8.2.2` | 8.3.5 |
| Pruebas y calidad (front) | Vitest · jsdom · ESLint · Prettier | `^4.1.11` · `^30.0.1` · `^10.10.0` · `3.9.6` | 4.1.12 · 30.1.3 · 10.13.0 · 3.9.6 |

Versiones instaladas obtenidas con `back/.venv/bin/pip list` y `npm ls --depth=0`.

---

## 3. Arquitectura del sistema

**Módulos reales y comunicación:**

1. **Interfaz web** (`front/`): SPA en Vue que consume la API por HTTP/JSON con un token Bearer (`front/src/api/cliente.js`).
2. **API REST** (`back/app/api/`): valida la entrada con Pydantic (`back/app/schemas/`), aplica autenticación y roles (`back/app/core/dependencias.py`) y delega en servicios (`back/app/services/`).
3. **Motor de inferencia** (`back/app/motor/`): se invoca con `analizar(base, hechos)` (`back/app/motor/__init__.py`).
4. **Base de conocimiento** (`knowledge/base_conocimiento.yaml`): se carga y valida al arrancar la API; si es inválida, la aplicación no arranca (`back/app/main.py`, `back/app/motor/base.py`).
5. **Persistencia** (`back/app/models/`): SQLite; cada análisis guarda entrada, resultado completo y versión de la base.

**Contraste con el artículo** («cuatro módulos: adquisición de hechos, base de conocimiento, motor de inferencia y salida de resultados; diseño en dos capas»):

| Elemento del artículo | Estado en el repositorio | Evidencia |
|---|---|---|
| Adquisición de hechos | **Coincide parcialmente.** Los hechos se capturan con un formulario web y respuestas guiadas, y la API los recibe según un contrato JSON versionado. El motor determina qué preguntar a continuación (preguntas pendientes). No existe una «ficha de extracción» ni extracción automática de facturas | `back/app/schemas/analisis.py`, `back/app/motor/preguntas.py`, `front/src/components/analisis/FacturaForm.vue`, `PreguntasForm.vue`, `docs/contrato-facturia.md` |
| Base de conocimiento IF–THEN | **Coincide.** 50 reglas con condiciones (`si`) y acciones (`entonces`) en YAML; cada regla cita su fundamento | `knowledge/base_conocimiento.yaml` |
| Motor por encadenamiento hacia adelante | **Coincide** (detalle abajo) | `back/app/motor/inferencia.py` |
| Salida de resultados (método, ajustes y justificación) | **Coincide.** Método sugerido, métodos descartados con motivo, valor en aduana, desglose de incrementables y no integrables, notas, traza con fundamento y versión de la base | `back/app/motor/salida.py:25` |
| Dos capas: aplicabilidad y cálculo | **Coincide.** La base se divide en tres módulos: `C1` (aplicabilidad, filtros F0–F5), `CM` (cascada de métodos 2 a 6, también de aplicabilidad) y `C2` (cálculo, solo método 1) | `knowledge/base_conocimiento.yaml` (`meta.modulos`) |
| — (no descrito en el artículo) | Interfaz web, usuarios con roles, historial persistente y panel de estadísticas | Secciones 6 y 1 |

**Estrategia de inferencia verificada:** encadenamiento hacia adelante con ciclo de reconocimiento y acción:
- Las reglas se ordenan por prioridad descendente; en caso de empate conservan el orden del YAML (`back/app/motor/base.py:117`).
- En cada vuelta se dispara la regla habilitada de mayor prioridad y se vuelve a evaluar desde el inicio (`back/app/motor/inferencia.py:57`, `_siguiente` en la línea 82).
- **Refracción:** cada regla se dispara una sola vez por análisis, lo que garantiza que el ciclo termina en a lo más 50 vueltas.
- Una regla está habilitada si todas sus condiciones son verdaderas y se conocen los hechos que usan sus acciones (`_habilitada`, línea 89; `requisitos`, `back/app/motor/acciones.py:34`).
- Las condiciones tienen tres resultados: verdadero, falso o desconocido (`back/app/motor/condiciones.py`). Un hecho desconocido no hace fallar la regla: la deja pendiente.
- Al terminar, el motor calcula las **preguntas pendientes** de una sola capa a la vez (`back/app/motor/preguntas.py:32`). El análisis queda `completo` cuando no hay preguntas pendientes.
- Los montos se manejan con `Decimal`; un `float` en la entrada se rechaza (`back/app/motor/hechos.py:49`). Las expresiones de `calcular` se evalúan con un intérprete aritmético restringido sobre `ast`, sin `eval()` (`back/app/motor/expresiones.py:36`).

---

## 4. Base de conocimiento (reglas)

**Versión:** 0.1.1 · **Estado declarado:** «Borrador — pendiente de validación con el experto aduanero» (`knowledge/base_conocimiento.yaml:10`).
**Conteo:** 50 reglas (C1: 17 · CM: 11 · C2: 22) y 54 hechos en el catálogo (34 que contesta el usuario, 7 de la factura y 13 derivados).
**Generación del Anexo C:** `python knowledge/generar_anexo_c.py knowledge/base_conocimiento.yaml docs/anexos/anexo-c.md` → «Anexo generado: docs/anexos/anexo-c.md (50 reglas, 54 hechos)».

Las acciones `nota` no se transcriben aquí; su texto está en el YAML y en el Anexo C.

| ID | Nombre | Prior. | Condiciones (todas) | Conclusión | Fundamento citado |
|---|---|---|---|---|---|
| C1-F0-01 | No existe compraventa para exportación | 100 | `hay_compraventa` = falso | descartar metodo 1 | Art. 64 LA; Art. 1.1 Acuerdo OMC |
| C1-F1-00 | Sin restricciones | 95 | `metodos_descartados` no contiene 1; `restriccion_existe` = falso | asignar `f1_superado` = verdadero | Art. 67 fr. I LA; Art. 1.1 a) Acuerdo OMC |
| C1-F1-01 | Restricción no permitida | 95 | `metodos_descartados` no contiene 1; `restriccion_existe` = verdadero; `restriccion_tipo` = otra | descartar metodo 1 | Art. 67 fr. I LA; Art. 1.1 a) Acuerdo OMC |
| C1-F1-02 | Restricción permitida | 95 | `metodos_descartados` no contiene 1; `restriccion_existe` = verdadero; `restriccion_tipo` ∈ {ley, zona, no_sustancial} | asignar `f1_superado` = verdadero; nota | Art. 67 fr. I incisos a) a c) LA; Art. 1.1 a) i) a iii) Acuerdo OMC |
| C1-F2-00 | Sin condiciones | 90 | `metodos_descartados` no contiene 1; `condicion_existe` = falso | asignar `f2_superado` = verdadero | Art. 67 fr. II LA; Art. 1.1 b) Acuerdo OMC |
| C1-F2-01 | Condición no cuantificable | 90 | `metodos_descartados` no contiene 1; `condicion_existe` = verdadero; `condicion_cuantificable` = falso | descartar metodo 1 | Art. 67 fr. II LA; Art. 1.1 b) Acuerdo OMC |
| C1-F2-02 | Condición cuantificable | 90 | `metodos_descartados` no contiene 1; `condicion_existe` = verdadero; `condicion_cuantificable` = verdadero | asignar `f2_superado` = verdadero; nota | Art. 64 LA; Nota interpretativa al Art. 1.1 b) Acuerdo OMC |
| C1-F3-00 | Sin reversión | 85 | `metodos_descartados` no contiene 1; `reversion_existe` = falso | asignar `f3_superado` = verdadero | Art. 67 fr. III LA; Art. 1.1 c) Acuerdo OMC |
| C1-F3-01 | Reversión no cuantificable | 85 | `metodos_descartados` no contiene 1; `reversion_existe` = verdadero; `reversion_cuantificable` = falso | descartar metodo 1 | Art. 67 fr. III LA; Art. 1.1 c) Acuerdo OMC |
| C1-F3-02 | Reversión cuantificable | 85 | `metodos_descartados` no contiene 1; `reversion_existe` = verdadero; `reversion_cuantificable` = verdadero | asignar `f3_superado` = verdadero; nota | Art. 67 fr. III y Art. 65 fr. IV LA; Art. 8.1 d) Acuerdo OMC |
| C1-F4-01 | Existe vinculación | 80 | `metodos_descartados` no contiene 1; `vinculacion_supuestos` no vacío | asignar `vinculados` = verdadero | Art. 68 LA; Art. 15.4 Acuerdo OMC |
| C1-F4-02 | No existe vinculación | 80 | `metodos_descartados` no contiene 1; `vinculacion_supuestos` vacío | asignar `vinculados` = falso | Art. 68 LA; Art. 15.4 Acuerdo OMC |
| C1-F5-00 | Sin vinculación que evaluar | 75 | `metodos_descartados` no contiene 1; `vinculados` = falso | asignar `f5_superado` = verdadero | Art. 67 fr. IV LA; Art. 1.1 d) Acuerdo OMC |
| C1-F5-01 | Vinculación que influyó en el precio | 75 | `metodos_descartados` no contiene 1; `vinculados` = verdadero; `vinculacion_influyo` = verdadero | descartar metodo 1 | Art. 67 fr. IV LA; Art. 1.1 d) y 1.2 Acuerdo OMC |
| C1-F5-02 | Vinculación sin influencia en el precio | 75 | `metodos_descartados` no contiene 1; `vinculados` = verdadero; `vinculacion_influyo` = falso | asignar `f5_superado` = verdadero; nota | Art. 67 fr. IV LA; Art. 1.2 Acuerdo OMC; Supuesto SP-01 |
| C1-FIN-01 | Método 1 aplicable | 70 | `hay_compraventa` = verdadero; `f1_superado` = verdadero; `f2_superado` = verdadero; `f3_superado` = verdadero; `f5_superado` = verdadero; `metodos_descartados` no contiene 1 | asignar `metodo_1_aplica` = verdadero; sugerir metodo 1 | Arts. 64 y 67 LA; Art. 1 Acuerdo OMC |
| C1-FIN-02 | Activar cascada de métodos | 70 | `metodos_descartados` contiene 1 | asignar `metodo_1_aplica` = falso; asignar `cascada_activa` = verdadero | Art. 71 LA; Art. 2 Acuerdo OMC |
| CM-M2-01 | Mercancías idénticas disponibles | 60 | `cascada_activa` = verdadero; `metodo_sugerido` desconocido; `hay_identicas_aceptadas` = verdadero | sugerir metodo 2; nota | Arts. 71 fr. I y 72 LA; Art. 2 Acuerdo OMC |
| CM-M2-02 | Sin mercancías idénticas | 60 | `cascada_activa` = verdadero; `metodo_sugerido` desconocido; `hay_identicas_aceptadas` = falso | descartar metodo 2 | Art. 72 LA; Art. 2 Acuerdo OMC |
| CM-M3-01 | Mercancías similares disponibles | 55 | `metodos_descartados` contiene 2; `metodo_sugerido` desconocido; `hay_similares_aceptadas` = verdadero | sugerir metodo 3 | Arts. 71 fr. II y 73 LA; Art. 3 Acuerdo OMC |
| CM-M3-02 | Sin mercancías similares | 55 | `metodos_descartados` contiene 2; `metodo_sugerido` desconocido; `hay_similares_aceptadas` = falso | descartar metodo 3 | Art. 73 LA; Art. 3 Acuerdo OMC |
| CM-M4-01 | Deductivo aplicable (orden normal) | 50 | `metodos_descartados` contiene 3; `invertir_4_5` = falso; `metodo_sugerido` desconocido; `hay_reventa_mx_90d` = verdadero | sugerir metodo 4; nota | Arts. 71 fr. III, 74 y 75 LA; Art. 5 Acuerdo OMC |
| CM-M4-02 | Deductivo aplicable (orden invertido) | 45 | `invertir_4_5` = verdadero; `metodos_descartados` contiene 5; `metodo_sugerido` desconocido; `hay_reventa_mx_90d` = verdadero | sugerir metodo 4 | Arts. 71 último párrafo, 74 y 75 LA; Art. 4 y 5 Acuerdo OMC |
| CM-M4-03 | Deductivo no aplicable | 50 | `metodos_descartados` contiene 3; `metodo_sugerido` desconocido; `hay_reventa_mx_90d` = falso | descartar metodo 4 | Arts. 74 y 75 LA; Art. 5 Acuerdo OMC |
| CM-M5-01 | Reconstruido aplicable (orden normal) | 45 | `invertir_4_5` = falso; `metodos_descartados` contiene 4; `metodo_sugerido` desconocido; `costos_productor_disponibles` = verdadero | sugerir metodo 5 | Arts. 71 fr. IV y 77 LA; Art. 6 Acuerdo OMC |
| CM-M5-02 | Reconstruido aplicable (orden invertido) | 50 | `invertir_4_5` = verdadero; `metodos_descartados` contiene 3; `metodo_sugerido` desconocido; `costos_productor_disponibles` = verdadero | sugerir metodo 5 | Arts. 71 último párrafo y 77 LA; Arts. 4 y 6 Acuerdo OMC |
| CM-M5-03 | Reconstruido no aplicable | 50 | `metodos_descartados` contiene 3; `metodo_sugerido` desconocido; `costos_productor_disponibles` = falso | descartar metodo 5 | Art. 77 LA; Art. 6 Acuerdo OMC |
| CM-M6-01 | Último recurso | 40 | `metodos_descartados` contiene 4; `metodos_descartados` contiene 5; `metodo_sugerido` desconocido | sugerir metodo 6; nota | Arts. 71 fr. V y 78 LA; Art. 7 Acuerdo OMC |
| C2-PRE-01 | Precio pagado o por pagar | 30 | `metodo_1_aplica` = verdadero; `condicion_existe` = falso | `valor_aduana_moneda_factura` = precio_total + pagos_indirectos | Art. 64 LA; Art. 1 y Nota interpretativa al Art. 1 Acuerdo OMC |
| C2-PRE-02 | Precio pagado con condición cuantificable | 30 | `metodo_1_aplica` = verdadero; `condicion_existe` = verdadero; `condicion_cuantificable` = verdadero | `valor_aduana_moneda_factura` = precio_total + pagos_indirectos + condicion_monto | Art. 64 LA; Art. 1 y Nota interpretativa al Art. 1 b) Acuerdo OMC |
| C2-INC-01 | Comisiones de venta | 25 | `metodo_1_aplica` = verdadero; `comisiones_venta` > 0 | sumar `comisiones_venta` | Art. 65 fr. I inciso a) LA; Art. 8.1 a) i) Acuerdo OMC |
| C2-INC-02 | Envases no incluidos | 25 | `metodo_1_aplica` = verdadero; `envases_no_incluidos` > 0 | sumar `envases_no_incluidos` | Art. 65 fr. I inciso b) LA; Art. 8.1 a) ii) Acuerdo OMC |
| C2-INC-03 | Embalaje no incluido | 25 | `metodo_1_aplica` = verdadero; `embalaje_no_incluido` > 0 | sumar `embalaje_no_incluido` | Art. 65 fr. I inciso c) LA; Art. 8.1 a) iii) Acuerdo OMC |
| C2-INC-04 | Embalaje ya facturado | 25 | `metodo_1_aplica` = verdadero; `embalaje_en_factura` > 0 | nota | Art. 65 fr. I inciso c) LA |
| C2-INC-05 | Transporte en EXW | 25 | `metodo_1_aplica` = verdadero; `incoterm` = EXW | sumar `carga_origen`, `flete_origen`, `flete_internacional`, `seguro`, `gastos_conexos` | Arts. 56 fr. I y 65 fr. I inciso d) LA; Art. 8.2 Acuerdo OMC |
| C2-INC-06 | Transporte en FCA, FAS y FOB | 25 | `metodo_1_aplica` = verdadero; `incoterm` ∈ {FCA, FAS, FOB} | sumar `flete_internacional`, `seguro`, `gastos_conexos` | Arts. 56 fr. I y 65 fr. I inciso d) LA; Art. 8.2 Acuerdo OMC |
| C2-INC-07 | Transporte en CFR y CPT | 25 | `metodo_1_aplica` = verdadero; `incoterm` ∈ {CFR, CPT} | sumar `seguro` | Art. 65 fr. I inciso d) LA; Art. 8.2 b) Acuerdo OMC |
| C2-INC-08 | Transporte en CIF y CIP | 25 | `metodo_1_aplica` = verdadero; `incoterm` ∈ {CIF, CIP} | nota | Art. 65 fr. I inciso d) LA; Art. 8.2 Acuerdo OMC |
| C2-INC-09 | Transporte en grupo D | 25 | `metodo_1_aplica` = verdadero; `incoterm` ∈ {DAP, DPU, DDP} | nota | Arts. 65 fr. I inciso d) y 66 LA; Supuesto SP-02 |
| C2-INC-10 | Bienes y servicios aportados (assists) | 25 | `metodo_1_aplica` = verdadero; `assists` > 0 | sumar `assists` | Art. 65 fr. II LA; Art. 8.1 b) Acuerdo OMC |
| C2-INC-11 | Regalías y licencias | 25 | `metodo_1_aplica` = verdadero; `regalias` > 0 | sumar `regalias` | Art. 65 fr. III LA; Art. 8.1 c) Acuerdo OMC |
| C2-INC-12 | Reversión al vendedor | 25 | `metodo_1_aplica` = verdadero; `reversion_existe` = verdadero; `reversion_cuantificable` = verdadero; `reversion_monto` > 0 | sumar `reversion_monto` | Art. 65 fr. IV LA; Art. 8.1 d) Acuerdo OMC |
| C2-NOI-01 | Servicios posteriores a la importación | 20 | `metodo_1_aplica` = verdadero; `no_integrables_post_importacion` > 0 | restar `no_integrables_post_importacion` | Art. 66 fr. I inciso a) LA; Nota interpretativa al Art. 1 Acuerdo OMC |
| C2-NOI-02 | Transporte dentro de México | 20 | `metodo_1_aplica` = verdadero; `flete_seguro_en_mexico` > 0 | restar `flete_seguro_en_mexico` | Art. 66 fr. I inciso b) LA; Nota interpretativa al Art. 1 Acuerdo OMC |
| C2-NOI-03 | Contribuciones mexicanas | 20 | `metodo_1_aplica` = verdadero; `contribuciones_mx` > 0 | restar `contribuciones_mx` | Art. 66 fr. I inciso c) LA; Nota interpretativa al Art. 1 Acuerdo OMC |
| C2-NOI-04 | Intereses por financiamiento | 20 | `metodo_1_aplica` = verdadero; `intereses_desglosados` > 0; `intereses_pactados_por_escrito` = verdadero | restar `intereses_desglosados` | Decisión del Comité de Valoración en Aduana de la OMC sobre intereses; Supuesto SP-03 (fundamento nacional por confirmar) |
| C2-TC-01 | Conversión a pesos | 10 | `metodo_1_aplica` = verdadero; `moneda` ≠ MXN | `valor_aduana_mxn` = valor_aduana_moneda_factura * tipo_cambio | Art. 56 LA; Art. 20 CFF; Supuesto SP-04 |
| C2-TC-02 | Factura en pesos | 10 | `metodo_1_aplica` = verdadero; `moneda` = MXN | `valor_aduana_mxn` = valor_aduana_moneda_factura | Art. 56 LA |
| C2-NOT-01 | Origen preferencial | 5 | `origen_preferencial_declarado` = verdadero | nota | Arts. 64 a 66 LA (por exclusión) |
| C2-NOT-02 | Comisiones de compra | 5 | `metodo_1_aplica` = verdadero; `comisiones_compra` > 0 | nota | Art. 65 fr. I inciso a) LA; Art. 8.1 a) i) Acuerdo OMC |

**Reglas nombradas en el artículo.** No existen identificadores con esos nombres; sí existen equivalentes funcionales:

| Nombre en el artículo | ¿Existe? | Equivalente en el repositorio |
|---|---|---|
| ValorTransaccion | Equivalente | C1-FIN-01 (concluye método 1 si se superan F0–F5) y C2-PRE-01/C2-PRE-02 (precio pagado) |
| VentaVinculada | Equivalente | C1-F4-01, C1-F4-02 (vinculación, Art. 68 LA) y C1-F5-00, C1-F5-01, C1-F5-02 (influencia en el precio, Art. 67 fr. IV LA) |
| MétodoSecundario | Equivalente | C1-FIN-02 (activa la cascada) y las 11 reglas CM-M2 a CM-M6 |
| AjustesIncrementables | Equivalente | C2-INC-01 a C2-INC-12 (Art. 65 LA); los no integrables están en C2-NOI-01 a C2-NOI-04 (Art. 66 LA) |

**Reglas pendientes o marcadas.** Sin marcas `TODO`, `FIXME`, `XXX` ni `HACK` en el código, la base ni los casos (comando `grep -rn -I -w -E 'TODO|FIXME|XXX|HACK' back/app back/tests front/src knowledge data` → 0 coincidencias). Pendientes declarados en el propio YAML:
- Estado de borrador de toda la base (línea 10).
- C2-NOI-04 (intereses): «Supuesto SP-03 (fundamento nacional por confirmar)» (línea 917).
- Supuestos provisionales SP-01 a SP-04 (sección 10).

---

## 5. Métodos de valoración cubiertos

| Método | Estado | Evidencia |
|---|---|---|
| 1. Valor de transacción | **Implementado completo** (aplicabilidad y cálculo) | Filtros C1-F0 a C1-F5, C1-FIN-01; cálculo C2-PRE-01/02, conversión C2-TC-01/02; casos `incoterm-*`, `air-power-italcer` |
| 2. Mercancías idénticas | **Parcial:** se sugiere con su fundamento; no calcula el valor | CM-M2-01/02; caso `f1-restriccion-no-permitida-metodo-2` |
| 3. Mercancías similares | **Parcial:** se sugiere; no calcula | CM-M3-01/02; caso `f2-condicion-no-cuantificable-metodo-3` |
| 4. Deductivo | **Parcial:** se sugiere, incluida la inversión 4 ↔ 5; no calcula | CM-M4-01/02/03; casos `f3-…-metodo-4`, `cascada-invertida-deductivo` |
| 5. Reconstruido | **Parcial:** se sugiere, incluida la inversión 4 ↔ 5; no calcula | CM-M5-01/02/03; casos `f5-…-metodo-5`, `cascada-invertida-reconstruido` |
| 6. Último recurso | **Parcial:** se sugiere con las prohibiciones del art. 78 como nota; no calcula | CM-M6-01; caso `cascada-ultimo-recurso` |
| Ajustes incrementables (Art. 65 LA) | **Implementado:** comisiones de venta, envases, embalaje, transporte y seguro según Incoterm, assists, regalías y reversión | C2-INC-01 a C2-INC-12; casos `incrementables-varios`, `reversion-cuantificable`, `incoterm-*` |
| No integrables (Art. 66 LA) | **Implementado:** servicios posteriores, transporte en México, contribuciones e intereses (SP-03) | C2-NOI-01 a C2-NOI-04; casos `incoterm-d-ddp`, `no-integrables-con-intereses` |

El cálculo del valor para los métodos 2 a 6 está fuera de alcance por diseño: es la tarjeta C03 del backlog (`docs/scrum.md`, sección 6). Las reglas de cálculo C2 exigen `metodo_1_aplica = verdadero`.

---

## 6. Módulo de usuarios

| Elemento | Estado | Evidencia |
|---|---|---|
| Roles `admin` y `aduanero` | **Implementado** | `back/app/models/usuario.py` (`Rol`) |
| Login con correo y contraseña | **Implementado:** `POST /auth/login` devuelve un JWT; `GET /auth/yo` | `back/app/api/auth.py` |
| Registro restringido al admin | **Implementado:** `POST /usuarios` exige rol admin y no hay registro público; el primer admin se crea con `python -m app.scripts.crear_admin` | `back/app/api/usuarios.py:22`, `back/app/scripts/crear_admin.py` |
| Gestión de usuarios (admin) | **Implementado:** listar, crear, cambiar nombre o rol, desactivar y reactivar; sin borrado; un admin no puede desactivarse ni quitarse su rol | `back/app/services/usuarios.py:93`; vista `front/src/views/UsuariosView.vue` |
| Usuario desactivado | **Implementado:** no inicia sesión (403) y su token deja de valer | `back/app/api/auth.py:20`, `back/app/core/dependencias.py:48` |
| Historial de análisis por usuario | **Implementado:** un aduanero ve solo los suyos y el admin, todos; paginado con filtros por fecha, método, estado y usuario | `back/app/services/analisis.py:59` (`consulta_visible`); `front/src/views/HistorialView.vue` |
| Inmutabilidad del análisis completo | **Implementado:** modificar un análisis completo responde 409 | `back/app/services/analisis.py:141` |
| Almacenamiento de contraseñas | **Implementado:** hash Argon2 (`argon2.PasswordHasher`) | `back/app/core/seguridad.py:14` |
| Sesión y token | **Implementado:** JWT HS256 con expiración configurable (480 min por defecto); el secreto debe tener al menos 32 caracteres o la API no arranca; el front guarda el token en `localStorage` | `back/app/core/seguridad.py:11`, `back/app/core/config.py:20`, `front/src/stores/sesion.js:26` |
| Cambio o recuperación de contraseña | **NO IMPLEMENTADO** | Sin rutas en `back/app/api/` |
| Revocación de token al cerrar sesión | **NO IMPLEMENTADO:** el cierre de sesión solo borra el token del navegador | `front/src/stores/sesion.js` |

---

## 7. Datos de prueba

**Ubicación:** `data/casos/*.json`; el formato está en `data/casos/README.md`. **Total:** 23 casos.

| Origen | Casos | Criterio |
|---|---|---|
| Real | 0 | No hay ningún caso construido íntegramente con datos reales |
| Mixto | 1 | `air-power-italcer` (`"fuente": "documento"`). Precio, moneda, Incoterm, embalaje y origen preferencial provienen de la factura revisada por el experto (`docs/arbol-decision-seva.md`, §5); el transporte y el tipo de cambio son **simulados** porque la factura no los trae (lo dice el propio caso) |
| Simulado | 22 | `"fuente": "simulado"` |

**Método esperado y razón de cada caso** (tomado del campo `descripcion` de cada archivo):

- `air-power-italcer` (mixto): Factura n.º 583 Air Power Group → Italcer, EXW Sassuolo, embalaje ya facturado y declaración de origen preferencial UE. Los montos de transporte y el tipo de cambio son simulados: la factura no los incluye.
- `borrador-capa-2-fob` (simulado): Capa 1 favorable con FOB: pregunta los conceptos de la Capa 2 que aplican a FOB
- `borrador-sin-respuestas` (simulado): Solo la factura: el motor pregunta los cinco filtros de la Capa 1
- `cascada-invertida-deductivo` (simulado): El importador pide invertir 4 y 5; no hay costos del productor: método 4
- `cascada-invertida-reconstruido` (simulado): El importador pide invertir 4 y 5; hay costos del productor: método 5 sin preguntar la reventa
- `cascada-ultimo-recurso` (simulado): Sin compraventa y ningún método secundario aplicable: método 6
- `condicion-cuantificable` (simulado): Condición cuantificable: su valor se suma al precio pagado
- `ejemplo-f0-sin-compraventa` (simulado): No hay compraventa: se descarta el método 1 y se pregunta por mercancías idénticas
- `f1-restriccion-no-permitida-metodo-2` (simulado): Restricción no permitida (F1); hay mercancías idénticas: método 2
- `f2-condicion-no-cuantificable-metodo-3` (simulado): Condición no cuantificable (F2); sin idénticas, con similares: método 3
- `f3-reversion-no-cuantificable-metodo-4` (simulado): Reversión no cuantificable (F3); hay reventa en México en 90 días: método 4
- `f5-vinculacion-influyo-metodo-5` (simulado): Vinculación que influyó en el precio (F5); solo hay costos del productor: método 5
- `factura-en-pesos-fca` (simulado): Factura en MXN (FCA): no se pregunta ni se aplica tipo de cambio
- `incoterm-c-cfr` (simulado): Grupo C (CFR): el flete ya viene en el precio; solo se suma el seguro
- `incoterm-c-cif` (simulado): Grupo C (CIF): flete y seguro ya vienen en el precio; no se suma transporte
- `incoterm-d-ddp` (simulado): Grupo D (DDP) tratado como CIF (SP-02): se restan transporte en México y contribuciones
- `incoterm-f-fob` (simulado): Grupo F (FOB): suma flete internacional, seguro y gastos conexos
- `incrementables-varios` (simulado): Comisiones de venta, envases, embalaje, assists y regalías se suman; las de compra no
- `intereses-sin-pacto-escrito` (simulado): Intereses desglosados pero no pactados por escrito: no se restan (SP-03)
- `no-integrables-con-intereses` (simulado): Se restan servicios posteriores a la importación e intereses pactados por escrito (SP-03)
- `restriccion-permitida` (simulado): Restricción limitada a la zona de reventa: es permitida y aplica el método 1
- `reversion-cuantificable` (simulado): Reversión cuantificable: el monto que regresa al vendedor se suma
- `vinculacion-sin-influencia` (simulado): Comprador y vendedor vinculados sin influencia en el precio: aplica el método 1 (SP-01)

**Datos sensibles.** El caso `air-power-italcer` contiene los nombres comerciales del comprador y del vendedor y el número de factura de un documento real; no está anonimizado en ese aspecto. No contiene RFC, domicilios completos, cuentas ni datos personales; menciona la ciudad de entrega (Sassuolo) (revisión del archivo). Los 22 casos simulados usan montos ficticios y no identifican empresas.

---

## 8. Verificación y resultados

### 8.1 Suites de pruebas (salida real)

| Suite | Comando | Resultado |
|---|---|---|
| Backend | `cd back && .venv/bin/pytest` | `223 passed in 18.01s` (0 fallidas) |
| Calidad backend | `.venv/bin/ruff check .` | `All checks passed!` |
| Frontend | `cd front && npx vitest run` | `Test Files 17 passed (17)` · `Tests 83 passed (83)` (0 fallidas) |
| Calidad frontend | `npm run lint` | sin errores |
| Integración continua | GitHub Actions en el PR #6 | jobs Back, Front y Base de conocimiento: `pass` |

Las 223 pruebas del backend incluyen `back/tests/test_casos.py`, que ejecuta los 23 casos de `data/casos/`.

### 8.2 Resultados por caso (salidas reales del motor)

Comando: un script temporal fuera del repositorio que llama a `app.motor.analizar` con la factura y las respuestas de cada caso y compara la salida con el bloque `esperado`, usando las mismas reglas de comparación que `back/tests/test_casos.py`. «Coincide» significa que **todas** las claves de `esperado` de ese caso coinciden. Cuando un caso no especifica un método o un valor esperado, se indica «no se especifica».

| Caso | Origen | Método esperado | Método determinado | Valor en aduana esperado | Valor calculado | Coincide | Reglas activadas |
|---|---|---|---|---|---|---|---|
| `air-power-italcer` | mixto¹ | 1 | 1 | 127491.00 MXN | 127491.000000 MXN (6071.00 EUR) | sí | 11: C1-F1-00, C1-F2-00, C1-F3-00, C1-F4-02, C1-F5-00, C1-FIN-01, C2-PRE-01, C2-INC-04, C2-INC-05, C2-TC-01, C2-NOT-01 |
| `borrador-capa-2-fob` | simulado | 1 | 1 (borrador; pendientes: 15) | — (no se especifica) | — (no calcula) | sí | 6: C1-F1-00, C1-F2-00, C1-F3-00, C1-F4-02, C1-F5-00, C1-FIN-01 |
| `borrador-sin-respuestas` | simulado | ninguno (borrador) | — (borrador; pendientes: 5) | — (no se especifica) | — (no calcula) | sí | 0:  |
| `cascada-invertida-deductivo` | simulado | 4 | 4 | — (no se especifica) | — (no calcula) | sí | 6: C1-F0-01, C1-FIN-02, CM-M2-02, CM-M3-02, CM-M5-03, CM-M4-02 |
| `cascada-invertida-reconstruido` | simulado | 5 | 5 | — (no se especifica) | — (no calcula) | sí | 5: C1-F0-01, C1-FIN-02, CM-M2-02, CM-M3-02, CM-M5-02 |
| `cascada-ultimo-recurso` | simulado | 6 | 6 | — (no se especifica) | — (no calcula) | sí | 7: C1-F0-01, C1-FIN-02, CM-M2-02, CM-M3-02, CM-M4-03, CM-M5-03, CM-M6-01 |
| `condicion-cuantificable` | simulado | 1 | 1 | 194250.00 MXN | 194250.000000 MXN (10500.00 USD) | sí | 9: C1-F1-00, C1-F2-02, C1-F3-00, C1-F4-02, C1-F5-00, C1-FIN-01, C2-PRE-02, C2-INC-08, C2-TC-01 |
| `ejemplo-f0-sin-compraventa` | simulado | — (no se especifica) | — (borrador; pendientes: 1) | — (no se especifica) | — (no calcula) | sí | 2: C1-F0-01, C1-FIN-02 |
| `f1-restriccion-no-permitida-metodo-2` | simulado | 2 | 2 | — (no se especifica) | — (no calcula) | sí | 3: C1-F1-01, C1-FIN-02, CM-M2-01 |
| `f2-condicion-no-cuantificable-metodo-3` | simulado | 3 | 3 | — (no se especifica) | — (no calcula) | sí | 5: C1-F1-00, C1-F2-01, C1-FIN-02, CM-M2-02, CM-M3-01 |
| `f3-reversion-no-cuantificable-metodo-4` | simulado | 4 | 4 | — (no se especifica) | — (no calcula) | sí | 7: C1-F1-00, C1-F2-00, C1-F3-01, C1-FIN-02, CM-M2-02, CM-M3-02, CM-M4-01 |
| `f5-vinculacion-influyo-metodo-5` | simulado | 5 | 5 | — (no se especifica) | — (no calcula) | sí | 10: C1-F1-00, C1-F2-00, C1-F3-00, C1-F4-01, C1-F5-01, C1-FIN-02, CM-M2-02, CM-M3-02, CM-M4-03, CM-M5-01 |
| `factura-en-pesos-fca` | simulado | — (no se especifica) | 1 | 54500.00 MXN | 54500.00 MXN (54500.00 MXN) | sí | 9: C1-F1-00, C1-F2-00, C1-F3-00, C1-F4-02, C1-F5-00, C1-FIN-01, C2-PRE-01, C2-INC-06, C2-TC-02 |
| `incoterm-c-cfr` | simulado | — (no se especifica) | 1 | 185925.00 MXN | 185925.000000 MXN (10050.00 USD) | sí | 9: C1-F1-00, C1-F2-00, C1-F3-00, C1-F4-02, C1-F5-00, C1-FIN-01, C2-PRE-01, C2-INC-07, C2-TC-01 |
| `incoterm-c-cif` | simulado | — (no se especifica) | 1 | 185000.00 MXN | 185000.000000 MXN (10000.00 USD) | sí | 9: C1-F1-00, C1-F2-00, C1-F3-00, C1-F4-02, C1-F5-00, C1-FIN-01, C2-PRE-01, C2-INC-08, C2-TC-01 |
| `incoterm-d-ddp` | simulado | — (no se especifica) | 1 | 149850.00 MXN | 149850.000000 MXN (8100.00 USD) | sí | 11: C1-F1-00, C1-F2-00, C1-F3-00, C1-F4-02, C1-F5-00, C1-FIN-01, C2-PRE-01, C2-INC-09, C2-NOI-02, C2-NOI-03, C2-TC-01 |
| `incoterm-f-fob` | simulado | 1 | 1 | 215155.00 MXN | 215155.000000 MXN (11630.00 USD) | sí | 9: C1-F1-00, C1-F2-00, C1-F3-00, C1-F4-02, C1-F5-00, C1-FIN-01, C2-PRE-01, C2-INC-06, C2-TC-01 |
| `incrementables-varios` | simulado | — (no se especifica) | 1 | 215525.00 MXN | 215525.000000 MXN (11650.00 USD) | sí | 15: C1-F1-00, C1-F2-00, C1-F3-00, C1-F4-02, C1-F5-00, C1-FIN-01, C2-PRE-01, C2-INC-01, C2-INC-02, C2-INC-03, C2-INC-08, C2-INC-10, C2-INC-11, C2-TC-01, C2-NOT-02 |
| `intereses-sin-pacto-escrito` | simulado | — (no se especifica) | 1 | 10000.00 (moneda factura) | 185000.000000 MXN (10000.00 USD) | sí | 9: C1-F1-00, C1-F2-00, C1-F3-00, C1-F4-02, C1-F5-00, C1-FIN-01, C2-PRE-01, C2-INC-08, C2-TC-01 |
| `no-integrables-con-intereses` | simulado | — (no se especifica) | 1 | 172975.00 MXN | 172975.000000 MXN (9350.00 USD) | sí | 11: C1-F1-00, C1-F2-00, C1-F3-00, C1-F4-02, C1-F5-00, C1-FIN-01, C2-PRE-01, C2-INC-08, C2-NOI-01, C2-NOI-04, C2-TC-01 |
| `restriccion-permitida` | simulado | 1 | 1 | — (no se especifica) | 185000.000000 MXN (10000.00 USD) | sí | 9: C1-F1-02, C1-F2-00, C1-F3-00, C1-F4-02, C1-F5-00, C1-FIN-01, C2-PRE-01, C2-INC-08, C2-TC-01 |
| `reversion-cuantificable` | simulado | — (no se especifica) | 1 | 198875.00 MXN | 198875.000000 MXN (10750.00 USD) | sí | 10: C1-F1-00, C1-F2-00, C1-F3-02, C1-F4-02, C1-F5-00, C1-FIN-01, C2-PRE-01, C2-INC-08, C2-INC-12, C2-TC-01 |
| `vinculacion-sin-influencia` | simulado | 1 | 1 | 10000.00 (moneda factura) | 185000.000000 MXN (10000.00 USD) | sí | 9: C1-F1-00, C1-F2-00, C1-F3-00, C1-F4-01, C1-F5-02, C1-FIN-01, C2-PRE-01, C2-INC-08, C2-TC-01 |

¹ Origen mixto (sección 7).

**Coincidencias:** 23 de 23 casos coinciden con su `esperado` en todas las claves verificadas. **Discrepancias:** 0.

**Procedencia del valor esperado.** Los valores esperados los escribió el equipo de desarrollo al crear cada caso, mediante cálculo manual: por ejemplo, FOB = 10,000.00 + 1,500.00 + 50.00 + 80.00 = 11,630.00 USD × 18.5000 = 215,155.00 MXN. El script que generó los 22 casos simulados no está versionado; los valores quedan registrados en cada JSON. Para `air-power-italcer` se aplicó la fórmula de `docs/arbol-decision-seva.md` §5 con montos de transporte simulados.

**No hay un esperado independiente:** ningún caso fue determinado por el experto aduanero ni contrastado con un pedimento, porque la sesión de validación (E5-T15) no se ha realizado. Por tanto, las coincidencias muestran que el motor es consistente con la base de conocimiento y con los cálculos del equipo, **no** que sus determinaciones sean correctas frente a la práctica aduanera. Esto último está **NO VERIFICADO**.

### 8.3 Tiempo de respuesta

**Método:** `time.perf_counter()` en Python, 20 repeticiones por caso.
- «Motor»: llamada en proceso a `app.motor.analizar`.
- «API»: `POST /analisis` mediante `fastapi.testclient.TestClient`, con SQLite en memoria. Incluye validación, motor, persistencia y serialización, pero no la red.

**Equipo:** Intel Core i5-1135G7 @ 2.40 GHz (8 hilos), 15 GiB de RAM, Linux 7.3.0-4-cachyos, Python 3.14.8.

| Caso | Motor mín | Motor mediana | Motor máx | API mín | API mediana | API máx |
|---|---|---|---|---|---|---|
| `air-power-italcer` | 1.50 | 1.55 | 1.71 | 11.58 | 12.69 | 32.24 |
| `borrador-capa-2-fob` | 1.10 | 1.19 | 1.29 | 10.44 | 11.80 | 22.53 |
| `borrador-sin-respuestas` | 0.62 | 0.70 | 1.12 | 10.08 | 12.32 | 15.76 |
| `cascada-invertida-deductivo` | 0.87 | 0.99 | 1.19 | 9.67 | 12.35 | 13.49 |
| `cascada-invertida-reconstruido` | 0.77 | 0.81 | 0.91 | 9.77 | 11.20 | 13.29 |
| `cascada-ultimo-recurso` | 0.95 | 1.04 | 1.97 | 10.52 | 11.47 | 13.06 |
| `condicion-cuantificable` | 1.36 | 1.41 | 1.98 | 10.78 | 11.97 | 14.04 |
| `ejemplo-f0-sin-compraventa` | 0.49 | 0.50 | 0.55 | 9.73 | 11.12 | 12.18 |
| `f1-restriccion-no-permitida-metodo-2` | 0.56 | 0.62 | 1.30 | 8.70 | 10.24 | 12.12 |
| `f2-condicion-no-cuantificable-metodo-3` | 0.63 | 0.69 | 0.74 | 11.94 | 13.50 | 22.60 |
| `f3-reversion-no-cuantificable-metodo-4` | 0.85 | 0.93 | 2.67 | 9.02 | 10.86 | 12.62 |
| `f5-vinculacion-influyo-metodo-5` | 0.91 | 0.97 | 1.07 | 9.45 | 11.03 | 13.30 |
| `factura-en-pesos-fca` | 1.17 | 1.23 | 1.36 | 11.01 | 14.16 | 24.04 |
| `incoterm-c-cfr` | 1.41 | 1.49 | 1.86 | 11.28 | 12.63 | 14.46 |
| `incoterm-c-cif` | 1.21 | 1.30 | 1.58 | 10.60 | 11.81 | 14.05 |
| `incoterm-d-ddp` | 1.50 | 1.57 | 2.84 | 9.52 | 10.94 | 12.78 |
| `incoterm-f-fob` | 1.22 | 1.24 | 1.40 | 10.17 | 11.93 | 14.78 |
| `incrementables-varios` | 1.85 | 1.96 | 2.39 | 11.60 | 13.58 | 14.95 |
| `intereses-sin-pacto-escrito` | 1.20 | 1.39 | 1.56 | 11.35 | 12.80 | 17.03 |
| `no-integrables-con-intereses` | 1.60 | 1.75 | 1.96 | 11.04 | 12.89 | 15.28 |
| `restriccion-permitida` | 1.32 | 1.43 | 2.51 | 11.12 | 12.44 | 13.84 |
| `reversion-cuantificable` | 1.42 | 1.48 | 1.61 | 10.47 | 11.59 | 12.83 |
| `vinculacion-sin-influencia` | 1.22 | 1.33 | 1.63 | 10.52 | 11.33 | 12.83 |

- **Motor (todas las muestras):** mínimo 0.49, mediana de las medianas por caso 1.24, máximo 2.84 ms
- **API (todas las muestras):** mínimo 8.70, mediana de las medianas por caso 11.93, máximo 32.24 ms

**NO VERIFICADO:** el tiempo extremo a extremo por red (navegador → servidor) y el tiempo de renderizado en el navegador.

---

## 9. Desarrollo del proyecto

Fuente: `git log` sobre `dev`. **50 commits** (44 de trabajo y 6 fusiones de pull requests), todos del mismo autor, entre el 29/10/2026 a las 00:41 y el 29/10/2026 a las 02:33 (UTC−6). 42 de los 44 commits de trabajo siguen Conventional Commits.

| Hora (UTC−6) | Hito |
|---|---|
| 00:41–00:48 | Commit inicial: README, base de conocimiento v0.1.0, árbol de decisión y generador del Anexo C |
| 01:08 | PR #1: plan Scrum (`docs/scrum.md`) |
| 01:26 | PR #2 (Sprint 0): monorepo, andamiaje del backend y del front, sistema de diseño y CI |
| 01:46 | PR #3 (Sprint 1): motor de inferencia (carga, operadores, acciones y encadenamiento), autenticación JWT/Argon2 y login |
| 01:52 | PR #4: validación del correo al crear usuarios |
| 02:16 | PR #5 (Sprint 2): base v0.1.1, preguntas pendientes, salida del motor, caso Air Power, contrato con FacturIA, API de análisis y de usuarios, asistente por capas |
| 02:33 | PR #6 (Sprint 3): batería de 23 casos, historial, estadísticas, resultado con traza, panel de inicio y gestión de usuarios |

---

## 10. Limitaciones técnicas observadas

**Cobertura normativa:**
- Los métodos 2 a 6 solo se sugieren; no calculan el valor (sección 5).
- Fuera de alcance y **NO IMPLEMENTADO** (`docs/scrum.md`, sección 6, tarjetas C01 a C06): clasificación arancelaria, cálculo de IGI e IVA, consulta automática del tipo de cambio e integración real con FacturIA (solo existe el contrato).
- Los hechos `fecha_factura` y `partidas` se capturan, pero ninguna regla los usa. En particular, la fecha no interviene en la elección del tipo de cambio.

**Supuestos provisionales codificados** (`knowledge/base_conocimiento.yaml`, líneas 23–35; pendientes de validar con el experto):
- **SP-01:** la declaración del usuario basta para demostrar que la vinculación no influyó en el precio.
- **SP-02:** los Incoterms del grupo D se tratan como CIF.
- **SP-03:** los intereses se restan solo si vienen desglosados y pactados por escrito.
- **SP-04:** el tipo de cambio lo captura el usuario.

**Validación de la base:** estado de borrador; las 7 preguntas abiertas para el experto siguen sin respuesta (`docs/validacion-experto.md`, plantilla sin llenar).

**Validación de entradas:** implementada con Pydantic (campos desconocidos rechazados, montos en `float` rechazados) y con la normalización contra el catálogo de hechos. Los dominios de moneda e Incoterm se comprueban contra el catálogo en `back/tests/test_contrato.py`.

**Seguridad (hechos observables):**
- El token se guarda en `localStorage`, lo que lo expone ante un posible XSS.
- No hay límite de intentos de inicio de sesión (sin coincidencias de `limit`, `throttl` o `intentos` en `back/app`).
- No existe revocación de tokens en el servidor; un token vale hasta que expira, salvo que el usuario se desactive.
- CORS permite todos los métodos y encabezados para los orígenes configurados (`back/app/main.py:36`).
- No hay configuración de HTTPS ni de despliegue (fuera de alcance).

**Persistencia:** SQLite local; el esquema se crea con `create_all` y no hay migraciones (`back/app/main.py:28`). Los filtros de fecha del historial usan días completos en UTC.

**Pruebas:**
- El front solo tiene pruebas unitarias en jsdom; no hay pruebas extremo a extremo (E4-T33 pendiente).
- **NO VERIFICADO:** el funcionamiento de la interfaz en un navegador real.
- La muestra no tiene casos reales completos (sección 7).

---

## 11. Trabajo futuro sustentado

Pendientes que el propio repositorio registra:

- **E5-T15:** sesión con el experto aduanero (7 preguntas, decisión sobre SP-01 a SP-04 y solicitud de 5 a 10 casos anonimizados) (`docs/scrum.md`, `docs/validacion-experto.md`).
- **E5-T29:** publicar la base v0.2.0 con los ajustes que valide el experto; bloqueada por E5-T15 (`docs/scrum.md`).
- **E1-T21:** incorporar los casos del experto a la batería (criterio pendiente en `docs/scrum.md`).
- **E4-T33:** prueba extremo a extremo del flujo del caso de referencia (`docs/scrum.md`, prioridad Should).
- **E6-T34 a E6-T37:** capítulo de desarrollo y resultados del documento, manual de usuario, exposición y versión 1.0 (`docs/scrum.md`, Sprint 4).
- **Backlog C01 a C06:** integración real con FacturIA, tipo de cambio automático, cálculo de los métodos 2 a 6, clasificación arancelaria e IGI/IVA, despliegue y exportación a PDF (`docs/scrum.md`, sección 6).
- **Fundamento nacional de C2-NOI-04** (intereses), marcado «por confirmar» en el YAML.

---

## 12. Discrepancias con el artículo

| # | Afirmación del artículo | Lo que muestra el repositorio |
|---|---|---|
| 1 | Las transacciones vinculadas se fundan en el «Art. 70 LA» | La base no cita el art. 70 en ninguna regla. La vinculación cita «Art. 68 LA; Art. 15.4 Acuerdo OMC» y su influencia en el precio, «Art. 67 fr. IV LA; Art. 1.1 d) y 1.2 Acuerdo OMC» (C1-F4-01, C1-F5-01) |
| 2 | Cuadro 1: idénticas y similares corresponden al «Art. 5» de la OMC | La base cita «Art. 2 Acuerdo OMC» para idénticas (CM-M2-01) y «Art. 3» para similares (CM-M3-01). Deductivo (Art. 5) y reconstruido (Art. 6) sí coinciden |
| 3 | Los métodos secundarios se fundan en los «Arts. 74 y 77 LA» | La base cubre los arts. 71 (orden e inversión 4 ↔ 5), 72, 73, 74–75, 77 y 78 LA |
| 4 | Regla de ejemplo: con factura de venta, sin restricciones y sin condiciones, el valor es el precio más los incrementables | El método 1 exige superar cinco filtros (F0 compraventa, F1 restricciones, F2 condiciones, F3 reversión, F5 vinculación) (C1-FIN-01). El cálculo además resta los no integrables (Art. 66) y convierte a pesos (Art. 56 LA, Art. 20 CFF) |
| 5 | Adquisición de hechos mediante una «ficha de extracción» | No existe ficha de extracción. Los hechos se capturan en un formulario web y con preguntas guiadas; la extracción automática de facturas (FacturIA) está **NO IMPLEMENTADA** (solo el contrato) |
| 6 | Resultados: «no se cuenta aún con un conjunto de casos (reales o simulados) procesado por el sistema» | Ya hay 23 casos procesados (22 simulados y 1 mixto) con 23 coincidencias contra su `esperado` (sección 8). Siguen sin existir casos reales completos |
| 7 | Muestra de casos documentales: facturas y, en su caso, pedimentos | No hay pedimentos en el repositorio; solo una factura real como base parcial de un caso |
| 8 | El sistema «determine el valor en aduana» | Solo calcula el valor para el método 1; los métodos 2 a 6 se sugieren sin calcular |
| 9 | Verificación: comparación contra la determinación manual del criterio normativo | Los esperados los calculó el equipo de desarrollo, no un especialista; no hay un esperado independiente (sección 8.2) |
| 10 | Validación cuantitativa con métricas de precisión, cobertura y tiempo de respuesta (trabajo futuro) | Precisión y cobertura: **NO IMPLEMENTADO**. El tiempo de respuesta se midió en esta revisión con un script no versionado (sección 8.3) |
| 11 | Encadenamiento hacia adelante | **Coincide.** Usa resolución de conflictos por prioridad y refracción (sección 3) |
| 12 | El artículo no menciona otros componentes | Existen interfaz web, usuarios con roles, historial persistente, estadísticas y traza explicativa con fundamento por regla |

---

## Resumen ejecutivo

- **Funciona (verificado con pruebas):** motor por encadenamiento hacia adelante sobre 50 reglas (v0.1.1, borrador); método 1 con aplicabilidad y cálculo (incrementables, no integrables y conversión); sugerencia de los métodos 2 a 6 con cascada e inversión 4 ↔ 5; preguntas pendientes; API con usuarios, roles, Argon2, JWT, historial y estadísticas; interfaz web en Vue.
- **No funciona o no existe:** cálculo del valor para los métodos 2 a 6, extracción automática de facturas, tipo de cambio automático, IGI e IVA, cambio de contraseña y pruebas extremo a extremo.
- **Cifras verificadas:** 223 pruebas del backend y 83 del front aprobadas, 0 fallidas; 23 casos (0 reales, 1 mixto y 22 simulados), 23 de 23 coincidencias, 0 discrepancias.
- **Tiempo:** mediana por caso de 0.50 a 1.96 ms en el motor y de 10.24 a 14.16 ms en la API en proceso.
- **Historial:** 50 commits.
- **NO VERIFICADO:**
  - la corrección normativa de las determinaciones frente a un experto;
  - el funcionamiento de la interfaz en un navegador real;
  - el tiempo extremo a extremo por red;
  - las respuestas del experto a las 7 preguntas abiertas.
