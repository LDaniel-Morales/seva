<script setup>
import { computed } from 'vue'
import { RouterLink, useRouter } from 'vue-router'

import { useSesionStore } from '@/stores/sesion'

const sesion = useSesionStore()
const router = useRouter()

function salir() {
  sesion.cerrarSesion()
  router.push({ name: 'login' })
}

const ENLACES = [
  { nombre: 'inicio', texto: 'Inicio' },
  { nombre: 'nuevo-analisis', texto: 'Nuevo análisis' },
  { nombre: 'historial', texto: 'Historial' },
  { nombre: 'usuarios', texto: 'Usuarios', soloAdmin: true },
]

const navegacion = computed(() => ENLACES.filter((enlace) => !enlace.soloAdmin || sesion.esAdmin))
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
      <div v-if="sesion.usuario" class="cuenta">
        <span class="cuenta__nombre">{{ sesion.usuario.nombre }}</span>
        <span class="cuenta__rol">{{ sesion.usuario.rol }}</span>
        <button type="button" class="cuenta__salir" @click="salir">Cerrar sesión</button>
      </div>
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

.cuenta {
  display: flex;
  flex-direction: column;
  gap: var(--espacio-1);
  margin-top: auto;
  padding: var(--espacio-4) var(--espacio-3) 0;
  border-top: 1px solid rgb(255 255 255 / 0.15);
}

.cuenta__nombre {
  font-weight: 600;
}

.cuenta__rol {
  font-size: 0.75rem;
  letter-spacing: 0.14em;
  text-transform: uppercase;
  color: var(--color-menta);
}

.cuenta__salir {
  align-self: flex-start;
  margin-top: var(--espacio-2);
  padding: 0;
  border: 0;
  background: none;
  color: #d1fae5;
  font: inherit;
  font-size: 0.875rem;
  text-decoration: underline;
  cursor: pointer;
}

.cuenta__salir:hover {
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

  .sidebar {
    flex-wrap: wrap;
  }

  /* En celular la navegación ocupa su propia fila y se desplaza si no cabe. */
  nav {
    flex-direction: row;
    order: 3;
    width: 100%;
    overflow-x: auto;
  }

  .sidebar__enlace {
    white-space: nowrap;
  }

  .cuenta {
    flex-direction: row;
    align-items: center;
    gap: var(--espacio-3);
    margin-top: 0;
    padding: 0;
    border-top: 0;
  }

  .cuenta__nombre,
  .cuenta__rol {
    display: none;
  }

  .cuenta__salir {
    margin-top: 0;
  }

  .contenido {
    padding: var(--espacio-4);
  }
}
</style>
