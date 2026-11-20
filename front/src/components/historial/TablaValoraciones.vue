<script setup>
import { computed } from 'vue'
import { RouterLink } from 'vue-router'

import BasePill from '@/components/BasePill.vue'
import { ESTADOS } from '@/utils/etiquetas'
import { formatearFechaCorta } from '@/utils/fechas'
import { formatearMonto } from '@/utils/montos'

// Tabla de valoraciones del prototipo (Mis valoraciones e Historial general): encabezado en
// verde bosque, filas clicables y paginación. "conAgente" agrega la columna del agente.
const props = defineProps({
  pagina: { type: Object, required: true }, // { elementos, total, pagina, tamano }
  conAgente: { type: Boolean, default: false },
  etiqueta: { type: String, required: true },
})
const emit = defineEmits(['abrir', 'pagina'])

const totalPaginas = computed(() =>
  Math.max(1, Math.ceil(props.pagina.total / props.pagina.tamano)),
)
</script>

<template>
  <div>
    <div class="tabla" :class="{ 'tabla--agente': conAgente }">
      <table :aria-label="etiqueta">
        <thead>
          <tr>
            <th scope="col">Folio</th>
            <th scope="col">Fecha</th>
            <th v-if="conAgente" scope="col">Agente</th>
            <th scope="col">Importador</th>
            <th scope="col">Mercancía</th>
            <th scope="col">Método</th>
            <th scope="col" class="numero">Valor en aduana</th>
            <th scope="col">Estado</th>
          </tr>
        </thead>
        <tbody v-if="pagina.elementos.length">
          <tr v-for="fila in pagina.elementos" :key="fila.id" @click="emit('abrir', fila)">
            <td class="mono folio">
              <!-- Con teclado se entra por el folio; con el ratón, por toda la fila. -->
              <RouterLink :to="{ name: 'analisis', params: { id: fila.id } }" @click.stop>
                {{ fila.folio ?? `#${fila.id}` }}
              </RouterLink>
            </td>
            <td class="mono suave">{{ formatearFechaCorta(fila.creado_en) }}</td>
            <td v-if="conAgente">{{ fila.usuario_nombre }}</td>
            <td class="mono">{{ fila.rfc_importador ?? '—' }}</td>
            <td class="texto">{{ fila.descripcion_mercancia ?? '—' }}</td>
            <td :class="{ suave: !fila.metodo_sugerido }">
              {{ fila.metodo_sugerido ? `Método ${fila.metodo_sugerido}` : 'Pendiente' }}
            </td>
            <td class="mono numero" :class="{ suave: !fila.valor_aduana_mxn }">
              {{ fila.valor_aduana_mxn ? formatearMonto(fila.valor_aduana_mxn) : '—' }}
            </td>
            <td>
              <BasePill :variante="fila.estado === 'completo' ? 'exito' : 'info'">
                {{ ESTADOS[fila.estado] }}
              </BasePill>
            </td>
          </tr>
        </tbody>
      </table>
      <div v-if="!pagina.elementos.length" class="tabla__vacio">
        <slot name="vacio" />
      </div>
    </div>

    <nav v-if="totalPaginas > 1" class="paginacion" aria-label="Páginas">
      <button
        type="button"
        class="paginacion__boton"
        :disabled="pagina.pagina <= 1"
        @click="emit('pagina', pagina.pagina - 1)"
      >
        Anterior
      </button>
      <span>Página {{ pagina.pagina }} de {{ totalPaginas }}</span>
      <button
        type="button"
        class="paginacion__boton"
        :disabled="pagina.pagina >= totalPaginas"
        @click="emit('pagina', pagina.pagina + 1)"
      >
        Siguiente
      </button>
    </nav>
  </div>
</template>

<style scoped>
.tabla {
  overflow-x: auto;
  border: 1px solid var(--border-1);
  border-radius: var(--radius-lg);
  background: var(--bg-surface);
}

table {
  width: 100%;
  border-collapse: collapse;
  font-size: 14px;
}

th {
  padding: 12px 12px;
  background: var(--seva-forest-900);
  color: #fff;
  font: var(--weight-semibold) 13px var(--font-body);
  text-align: left;
  white-space: nowrap;
}

td {
  padding: 14px 12px;
  border-top: 1px solid var(--border-1);
  white-space: nowrap;
}

th:first-child,
td:first-child {
  padding-left: 20px;
}

th:last-child,
td:last-child {
  padding-right: 20px;
}

tbody tr {
  cursor: pointer;
}

tbody tr:hover {
  background: var(--bg-tint);
}

.folio a {
  color: inherit;
  text-decoration: none;
}

.folio a:hover {
  text-decoration: underline;
}

.folio {
  color: var(--seva-forest-900);
  font-size: 13px;
  font-weight: var(--weight-semibold);
}

.mono {
  font-size: 13px;
}

.texto {
  min-width: 160px;
  white-space: normal;
}

.numero {
  text-align: right;
}

.suave {
  color: var(--fg-2);
}

.tabla__vacio {
  display: grid;
  justify-items: center;
  gap: 8px;
  padding: 48px 20px;
  border-top: 1px solid var(--border-1);
  text-align: center;
}

.paginacion {
  display: flex;
  align-items: center;
  justify-content: flex-end;
  gap: 16px;
  margin-top: 14px;
  color: var(--fg-2);
  font-size: 14px;
}

.paginacion__boton {
  padding: 0;
  border: 0;
  background: transparent;
  color: var(--seva-emerald-700);
  font: var(--weight-semibold) 14px var(--font-body);
  cursor: pointer;
}

.paginacion__boton:disabled {
  color: var(--seva-slate-400);
  cursor: not-allowed;
}
</style>
