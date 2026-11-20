<script setup>
import { computed } from 'vue'
import { RouterLink } from 'vue-router'

import BaseAlert from '@/components/BaseAlert.vue'
import { useListaValoraciones } from '@/composables/useListaValoraciones'
import TablaValoraciones from './TablaValoraciones.vue'

// Mis valoraciones (agente): búsqueda por folio, RFC o mercancía y acceso a una nueva.
const { filtros, pagina, cargando, error, aplicar, abrir } = useListaValoraciones(['q'])

const subtitulo = computed(() => {
  if (!pagina.value) return ''
  const n = pagina.value.total
  if (filtros.value.q)
    return n === 1 ? '1 coincide con la búsqueda' : `${n} coinciden con la búsqueda`
  return n === 1 ? '1 valoración registrada' : `${n} valoraciones registradas`
})
</script>

<template>
  <section>
    <div class="pagina__encabezado">
      <div class="pagina__titulo">
        <h1>Mis valoraciones</h1>
        <p class="pagina__contexto">{{ subtitulo }}</p>
      </div>
      <div class="acciones">
        <form role="search" @submit.prevent="aplicar()">
          <input
            v-model="filtros.q"
            type="search"
            class="buscar"
            aria-label="Buscar por folio, RFC o mercancía"
            placeholder="Buscar por folio, RFC o mercancía"
            @change="aplicar()"
          />
        </form>
        <RouterLink :to="{ name: 'nuevo-analisis' }" class="nueva">Nueva valoración</RouterLink>
      </div>
    </div>

    <BaseAlert v-if="error" tono="error" :titulo="error" />
    <p v-else-if="cargando && !pagina" class="estado">Cargando valoraciones…</p>
    <TablaValoraciones
      v-else-if="pagina"
      :pagina="pagina"
      etiqueta="Mis valoraciones"
      @abrir="abrir"
      @pagina="aplicar"
    >
      <template #vacio>
        <template v-if="filtros.q">
          <strong>No hay valoraciones que coincidan con la búsqueda</strong>
          <span class="estado">Revise el folio, RFC o mercancía capturados.</span>
        </template>
        <template v-else>
          <strong>Aún no hay valoraciones</strong>
          <RouterLink :to="{ name: 'nuevo-analisis' }">Crear la primera valoración</RouterLink>
        </template>
      </template>
    </TablaValoraciones>
  </section>
</template>

<style scoped>
.acciones {
  display: flex;
  align-items: center;
  gap: 12px;
}

.buscar {
  width: 300px;
  height: 42px;
  padding: 0 14px;
  border: 1px solid var(--border-2);
  border-radius: var(--radius-sm);
  background: var(--bg-surface);
  color: var(--fg-1);
  font: var(--weight-regular) 14px var(--font-body);
  outline: none;
}

.buscar:focus {
  border-color: var(--seva-emerald-600);
  box-shadow: 0 0 0 3px rgb(5 150 105 / 0.2);
}

.nueva {
  display: inline-flex;
  align-items: center;
  height: 42px;
  padding: 0 18px;
  border-radius: var(--radius-sm);
  background: var(--seva-forest-900);
  color: #fff;
  font: var(--weight-semibold) 14px var(--font-body);
  text-decoration: none;
  white-space: nowrap;
}

.nueva:hover {
  background: var(--seva-forest-800);
}

.estado {
  color: var(--fg-2);
  font-size: 14px;
}

@media (max-width: 900px) {
  .acciones {
    flex-wrap: wrap;
  }

  .buscar {
    width: 100%;
  }
}
</style>
