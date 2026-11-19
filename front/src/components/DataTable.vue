<script setup>
// Tabla del sistema de diseño: encabezado en mayúsculas, separadores finos y filas clicables.
// Cada celda se puede personalizar con el slot "celda-<clave>".
defineProps({
  columnas: { type: Array, required: true }, // [{ clave, texto, alinear?, mono? }]
  filas: { type: Array, required: true },
  claveFila: { type: String, default: 'id' },
  etiqueta: { type: String, required: true },
  clicable: { type: Boolean, default: false },
  vacio: { type: String, default: 'No hay registros.' },
})

const emit = defineEmits(['seleccionar'])

function teclear(evento, fila) {
  if (evento.key === 'Enter' || evento.key === ' ') {
    evento.preventDefault()
    emit('seleccionar', fila)
  }
}
</script>

<template>
  <div class="tabla">
    <table v-if="filas.length">
      <caption class="solo-lectores">
        {{
          etiqueta
        }}
      </caption>
      <thead>
        <tr>
          <th
            v-for="columna in columnas"
            :key="columna.clave"
            scope="col"
            :class="`tabla__celda--${columna.alinear ?? 'inicio'}`"
          >
            {{ columna.texto }}
          </th>
        </tr>
      </thead>
      <tbody>
        <tr
          v-for="fila in filas"
          :key="fila[claveFila]"
          :class="{ 'tabla__fila--clicable': clicable }"
          :tabindex="clicable ? 0 : undefined"
          @click="clicable && emit('seleccionar', fila)"
          @keydown="clicable && teclear($event, fila)"
        >
          <td
            v-for="columna in columnas"
            :key="columna.clave"
            :class="[`tabla__celda--${columna.alinear ?? 'inicio'}`, { mono: columna.mono }]"
          >
            <slot :name="`celda-${columna.clave}`" :fila="fila" :valor="fila[columna.clave]">
              {{ fila[columna.clave] }}
            </slot>
          </td>
        </tr>
      </tbody>
    </table>
    <div v-else class="tabla__vacio">
      <slot name="vacio">
        <p>{{ vacio }}</p>
      </slot>
    </div>
  </div>
</template>

<style scoped>
.tabla {
  overflow-x: auto;
  border: 1px solid var(--border-1);
  border-radius: var(--radius-lg);
  background: var(--bg-surface);
  box-shadow: var(--shadow-card);
}

table {
  width: 100%;
  border-collapse: collapse;
  font-size: 14px;
}

th {
  padding: 12px 16px;
  border-bottom: 1px solid var(--border-1);
  background: var(--seva-gray-50);
  color: var(--fg-2);
  font: var(--weight-semibold) 12px/1.3 var(--font-body);
  letter-spacing: 0.06em;
  text-transform: uppercase;
  white-space: nowrap;
}

td {
  padding: 14px 16px;
  border-bottom: 1px solid var(--border-1);
  color: var(--fg-1);
  vertical-align: middle;
}

tbody tr:last-child td {
  border-bottom: 0;
}

td.mono {
  font-family: var(--font-mono);
  font-size: 13px;
  font-variant-numeric: tabular-nums;
  white-space: nowrap;
}

.tabla__celda--inicio {
  text-align: left;
}

.tabla__celda--fin {
  text-align: right;
}

.tabla__celda--centro {
  text-align: center;
}

.tabla__fila--clicable {
  cursor: pointer;
  transition: background var(--dur-fast);
}

.tabla__fila--clicable:hover,
.tabla__fila--clicable:focus-visible {
  background: var(--seva-mint-50);
}

.tabla__vacio {
  display: grid;
  justify-items: center;
  gap: var(--space-2);
  padding: 48px 24px;
  color: var(--fg-2);
  text-align: center;
}
</style>
