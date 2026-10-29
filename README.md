# SEVA · Sistema Experto de Valoración Aduanera

Sistema experto que sugiere el método de valoración aduanera aplicable a una importación en México y, cuando aplica el valor de transacción, calcula el valor en aduana con sus ajustes. Cada conclusión incluye su fundamento legal (Ley Aduanera, arts. 64 a 78).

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

Plan, backlog y convenciones de ramas y commits en [docs/scrum.md](docs/scrum.md).
