# SEVA · front

Interfaz de SEVA en Vue 3 + Vite, con Vue Router y Pinia.

## Comandos

```sh
npm install
npm run dev          # servidor de desarrollo en http://localhost:5173
npm run build        # compilación de producción
npm run test         # pruebas con Vitest
npm run lint         # ESLint
npm run format       # Prettier sobre src/
```

La URL de la API se configura en `.env` (ver `.env.example`).

## Estructura

```
src/
├── api/          # cliente HTTP y llamadas a la API
├── components/   # componentes reutilizables
├── router/       # rutas y guardas
├── stores/       # stores de Pinia
└── views/        # vistas por ruta
```
