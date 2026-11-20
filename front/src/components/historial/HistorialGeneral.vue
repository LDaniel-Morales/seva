<script setup>
import { computed, ref } from 'vue'

import { listarUsuarios } from '@/api/usuarios'
import BaseAlert from '@/components/BaseAlert.vue'
import { useListaValoraciones } from '@/composables/useListaValoraciones'
import { ESTADOS } from '@/utils/etiquetas'
import TablaValoraciones from './TablaValoraciones.vue'

// Historial general (admin): valoraciones de todos los agentes con filtros, en solo lectura.
const { filtros, pagina, cargando, error, aplicar, limpiar, abrir, hayFiltros } =
  useListaValoraciones(['q', 'usuario_id', 'metodo', 'estado', 'desde', 'hasta'])

const METODOS = ['1', '2', '3', '4', '5', '6']
const agentes = ref([])
listarUsuarios()
  .then((lista) => (agentes.value = lista))
  .catch(() => {})

const conteo = computed(() => {
  if (!pagina.value) return ''
  const { elementos, total } = pagina.value
  const sustantivo = total === 1 ? 'valoración' : 'valoraciones'
  return `Mostrando ${elementos.length} de ${total} ${sustantivo}`
})
</script>

<template>
  <section>
    <div class="pagina__encabezado">
      <div class="pagina__titulo">
        <h1>Historial general</h1>
        <p class="pagina__contexto">Valoraciones de todos los agentes, en modo de solo lectura.</p>
      </div>
    </div>

    <form class="filtros" role="search" @submit.prevent="aplicar()">
      <div class="filtro">
        <label for="filtro-q">Buscar</label>
        <input
          id="filtro-q"
          v-model="filtros.q"
          type="search"
          placeholder="Folio, RFC o mercancía"
          @change="aplicar()"
        />
      </div>
      <div class="filtro">
        <label for="filtro-agente">Agente</label>
        <select id="filtro-agente" v-model="filtros.usuario_id" @change="aplicar()">
          <option value="">Todos</option>
          <option v-for="agente in agentes" :key="agente.id" :value="String(agente.id)">
            {{ agente.nombre }}
          </option>
        </select>
      </div>
      <div class="filtro">
        <label for="filtro-metodo">Método</label>
        <select id="filtro-metodo" v-model="filtros.metodo" @change="aplicar()">
          <option value="">Todos</option>
          <option v-for="m in METODOS" :key="m" :value="m">Método {{ m }}</option>
          <option value="pendiente">Pendiente</option>
        </select>
      </div>
      <div class="filtro">
        <label for="filtro-estado">Estado</label>
        <select id="filtro-estado" v-model="filtros.estado" @change="aplicar()">
          <option value="">Todos</option>
          <option v-for="(texto, valor) in ESTADOS" :key="valor" :value="valor">{{ texto }}</option>
        </select>
      </div>
      <div class="filtro">
        <label for="filtro-desde">Desde</label>
        <input
          id="filtro-desde"
          v-model="filtros.desde"
          type="date"
          class="mono"
          @change="aplicar()"
        />
      </div>
      <div class="filtro">
        <label for="filtro-hasta">Hasta</label>
        <input
          id="filtro-hasta"
          v-model="filtros.hasta"
          type="date"
          class="mono"
          @change="aplicar()"
        />
      </div>
      <button type="button" class="limpiar" @click="limpiar">Limpiar</button>
    </form>

    <BaseAlert v-if="error" tono="error" :titulo="error" />
    <p v-else-if="cargando && !pagina" class="estado">Cargando historial…</p>
    <template v-else-if="pagina">
      <p class="estado conteo">{{ conteo }}</p>
      <TablaValoraciones
        :pagina="pagina"
        con-agente
        etiqueta="Historial general"
        @abrir="abrir"
        @pagina="aplicar"
      >
        <template #vacio>
          <strong>No hay valoraciones con estos filtros</strong>
          <span class="estado">Amplíe el rango de fechas o quite alguno de los filtros.</span>
          <button v-if="hayFiltros()" type="button" class="limpiar-vacio" @click="limpiar">
            Limpiar filtros
          </button>
        </template>
      </TablaValoraciones>
    </template>
  </section>
</template>

<style scoped>
.filtros {
  display: grid;
  grid-template-columns: minmax(0, 1.6fr) repeat(3, minmax(0, 1fr)) 150px 150px auto;
  gap: 12px;
  align-items: end;
  margin-bottom: 20px;
}

.filtro {
  display: grid;
  gap: 6px;
}

.filtro label {
  color: var(--fg-2);
  font: var(--weight-medium) 13px var(--font-body);
}

.filtro input,
.filtro select {
  width: 100%;
  min-width: 0;
  height: 40px;
  padding: 0 10px;
  border: 1px solid var(--border-2);
  border-radius: var(--radius-sm);
  background: var(--bg-surface);
  color: var(--fg-1);
  font: var(--weight-regular) 14px var(--font-body);
  outline: none;
}

.filtro input.mono {
  font: var(--weight-regular) 13px var(--font-mono);
}

.filtro input:focus,
.filtro select:focus {
  border-color: var(--seva-emerald-600);
  box-shadow: 0 0 0 3px rgb(5 150 105 / 0.2);
}

.limpiar {
  height: 40px;
  padding: 0 12px;
  border: 0;
  border-radius: var(--radius-sm);
  background: transparent;
  color: var(--seva-emerald-700);
  font: var(--weight-semibold) 14px var(--font-body);
  white-space: nowrap;
  cursor: pointer;
}

.limpiar:hover {
  background: var(--bg-tint);
}

.limpiar-vacio {
  height: 38px;
  margin-top: 8px;
  padding: 0 16px;
  border: 1px solid var(--seva-emerald-600);
  border-radius: var(--radius-sm);
  background: var(--bg-surface);
  color: var(--seva-emerald-700);
  font: var(--weight-semibold) 14px var(--font-body);
  cursor: pointer;
}

.estado {
  color: var(--fg-2);
  font-size: 14px;
}

.conteo {
  margin-bottom: 12px;
}

@media (max-width: 1100px) {
  .filtros {
    grid-template-columns: repeat(3, minmax(0, 1fr));
  }
}
</style>
