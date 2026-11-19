<script setup>
import { computed } from 'vue'

import { METODOS } from '@/utils/etiquetas'

// Barras horizontales de una sola serie (valoraciones concluidas por método sugerido).
// Es una tabla con barras: cada fila trae su número y porcentaje escritos, sin depender del color.
const props = defineProps({
  porMetodo: { type: Array, required: true },
})

const total = computed(() => props.porMetodo.reduce((suma, fila) => suma + fila.total, 0))
const maximo = computed(() => Math.max(1, ...props.porMetodo.map((fila) => fila.total)))

const filas = computed(() =>
  props.porMetodo.map((fila) => ({
    ...fila,
    nombre: METODOS[fila.metodo],
    ancho: `${(fila.total / maximo.value) * 100}%`,
    porcentaje: total.value ? Math.round((fila.total / total.value) * 100) : 0,
  })),
)
</script>

<template>
  <p v-if="!total" class="vacio">Aún no hay valoraciones concluidas.</p>
  <table v-else class="distribucion">
    <caption class="oculto">
      Valoraciones concluidas por método sugerido
    </caption>
    <thead class="oculto">
      <tr>
        <th scope="col">Método</th>
        <th scope="col">Proporción</th>
        <th scope="col">Análisis</th>
      </tr>
    </thead>
    <tbody>
      <tr
        v-for="fila in filas"
        :key="fila.metodo"
        :title="`Método ${fila.metodo}: ${fila.total} análisis (${fila.porcentaje} %)`"
      >
        <th scope="row">
          <span class="distribucion__numero">{{ fila.metodo }}</span>
          {{ fila.nombre }}
        </th>
        <td class="distribucion__pista" aria-hidden="true">
          <span v-if="fila.total" class="distribucion__barra" :style="{ width: fila.ancho }" />
        </td>
        <td class="distribucion__valor">
          {{ fila.total }} <small>({{ fila.porcentaje }} %)</small>
        </td>
      </tr>
    </tbody>
  </table>
</template>

<style scoped>
.distribucion {
  width: 100%;
  border-top: 1px solid var(--border-1);
  border-collapse: collapse;
  font-size: 14px;
}

.distribucion th,
.distribucion td {
  padding: 10px 0;
  border-bottom: 1px solid var(--border-1);
}

.distribucion th {
  width: 45%;
  padding-right: var(--espacio-4);
  font-weight: 400;
  text-align: left;
  color: var(--color-texto);
}

.distribucion__numero {
  display: inline-block;
  width: 1.25rem;
  font-family: var(--font-mono);
  font-size: 12px;
  font-weight: 600;
  color: var(--fg-2);
}

/* Pista recesiva; la barra arranca en la línea base y redondea solo su extremo de dato. */
.distribucion__pista {
  width: 40%;
  border-left: 1px solid var(--color-borde);
}

.distribucion__barra {
  display: block;
  height: 10px;
  border-radius: 0 4px 4px 0;
  background: var(--color-esmeralda);
}

tr:hover .distribucion__barra {
  background: var(--color-bosque);
}

.distribucion__valor {
  padding-left: var(--espacio-3) !important;
  text-align: right;
  white-space: nowrap;
  font-weight: 600;
}

.distribucion__valor small {
  font-weight: 400;
  color: var(--color-texto-suave);
}

.vacio {
  color: var(--color-texto-suave);
}

.oculto {
  position: absolute;
  width: 1px;
  height: 1px;
  overflow: hidden;
  clip-path: inset(50%);
}
</style>
