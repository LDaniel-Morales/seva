<script setup>
import { RouterLink } from 'vue-router'

// Las vistas de análisis, historial y usuarios se agregan aquí conforme existan sus rutas.
const navegacion = [{ nombre: 'inicio', texto: 'Inicio' }]
</script>

<template>
  <div class="layout">
    <aside class="sidebar">
      <div class="marca">
        <span class="marca__nombre">SEVA</span>
        <span class="marca__descripcion">Valoración aduanera</span>
      </div>
      <nav aria-label="Navegación principal">
        <RouterLink
          v-for="item in navegacion"
          :key="item.nombre"
          :to="{ name: item.nombre }"
          class="sidebar__enlace"
        >
          {{ item.texto }}
        </RouterLink>
      </nav>
    </aside>
    <main class="contenido">
      <slot />
    </main>
  </div>
</template>

<style scoped>
.layout {
  display: grid;
  grid-template-columns: var(--ancho-sidebar) 1fr;
  min-height: 100vh;
}

.sidebar {
  display: flex;
  flex-direction: column;
  gap: var(--espacio-8);
  padding: var(--espacio-6) var(--espacio-4);
  background: var(--color-bosque);
  color: #fff;
}

.marca {
  display: flex;
  flex-direction: column;
  padding: 0 var(--espacio-3);
}

.marca__nombre {
  font-family: var(--fuente-titulos);
  font-size: 1.5rem;
  font-weight: 700;
  letter-spacing: 0.04em;
}

.marca__descripcion {
  font-size: 0.75rem;
  letter-spacing: 0.14em;
  text-transform: uppercase;
  color: var(--color-menta);
}

nav {
  display: flex;
  flex-direction: column;
  gap: var(--espacio-1);
}

.sidebar__enlace {
  padding: var(--espacio-2) var(--espacio-3);
  border-radius: var(--radio-control);
  color: #d1fae5;
  text-decoration: none;
}

.sidebar__enlace:hover,
.sidebar__enlace.router-link-exact-active {
  background: rgb(255 255 255 / 0.1);
  color: #fff;
}

.contenido {
  padding: var(--espacio-8);
  min-width: 0;
}

@media (max-width: 768px) {
  .layout {
    grid-template-columns: 1fr;
  }

  .sidebar {
    flex-direction: row;
    align-items: center;
    justify-content: space-between;
    gap: var(--espacio-4);
    padding: var(--espacio-3) var(--espacio-4);
  }

  nav {
    flex-direction: row;
  }

  .contenido {
    padding: var(--espacio-4);
  }
}
</style>
