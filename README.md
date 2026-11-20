# SEVA · Sistema Experto de Valoración Aduanera

Sistema experto que sugiere el método de valoración aduanera aplicable a una importación en México y, cuando aplica el valor de transacción, calcula el valor en aduana con sus ajustes. Cada conclusión incluye su fundamento legal (Ley Aduanera, arts. 64 a 78).

## Qué hace

- **Asistente por pasos.** Primero se capturan los datos de la operación, con sus partidas a mano o desde FacturIA. Después se contesta una pregunta a la vez: filtros F0 a F5 del método 1 y, si se descarta, la cascada de los métodos 2 a 6. Al final se revisan las respuestas y, si aplica el método 1, se calcula el valor en aduana.
- **Explicación con fundamento.** Cada regla aplicada cita su artículo y enlaza al visor de la Ley Aduanera. Cada pregunta tiene una ayuda sencilla con ejemplo.
- **Valoraciones con folio** `SEVA-AAAA-NNNN`, en borrador hasta que se guardan. Tienen un detalle (resumen, respuestas, cálculo y bitácora) y un dictamen imprimible en PDF.
- **Consulta.** Mis valoraciones para el agente y el historial general para el admin, con búsqueda y filtros. También están el visor de la Ley Aduanera (búsqueda y artículos clave) y la Base de reglas, que explica cómo decide SEVA.
- **Usuarios.** Solo el admin da de alta, cambia el rol y desactiva usuarios.

| Asistente | Detalle | Marco legal |
|---|---|---|
| ![Asistente: una pregunta a la vez con el recorrido de filtros](docs/capturas/asistente.jpg) | ![Detalle de una valoración concluida](docs/capturas/detalle.jpg) | ![Visor de la Ley Aduanera](docs/capturas/marco-legal.jpg) |

## Estructura

```
seva/
├── back/        # API y motor de inferencia (Python 3.12+, FastAPI)
├── front/       # Interfaz (Vue 3 + Vite)
├── knowledge/   # Base de conocimiento (YAML) y generador del Anexo C
├── data/casos/  # Casos de prueba anonimizados
└── docs/        # Árbol de decisión, anexos y plan Scrum
```

## Comandos

```bash
# Backend
cd back
uv sync --extra dev               # o: python -m venv .venv && .venv/bin/pip install -e ".[dev]"
cp .env.example .env              # y define SEVA_JWT_SECRETO (mínimo 32 caracteres)
python -m app.scripts.crear_admin # crea el primer usuario admin
uvicorn app.main:app --reload     # http://localhost:8000/docs
pytest
ruff check .

# Frontend
cd front
npm install
npm run dev                       # http://localhost:5173
npm run build
npm run test
npm run lint                      # npm run format para aplicar Prettier

# Base de conocimiento: regenerar el Anexo C después de cambiar el YAML
python knowledge/generar_anexo_c.py knowledge/base_conocimiento.yaml docs/anexos/anexo-c.md
```

La configuración se toma de `back/.env` y `front/.env` (ver los `.env.example`).

## Forma de trabajo

Plan, backlog y convenciones de ramas y commits en [docs/scrum.md](docs/scrum.md). El rediseño se planeó en [docs/scrum2.md](docs/scrum2.md).
