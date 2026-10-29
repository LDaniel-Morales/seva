<script setup>
import { computed } from 'vue'

// actual: 'factura' | 'C1' | 'CM' | 'C2' | 'resultado'
// cascada: true si se descartó el método 1, false si aplica, null si aún no se sabe
const props = defineProps({
  actual: { type: String, required: true },
  cascada: { type: Boolean, default: null },
})

const PASOS = [
  { clave: 'factura', texto: 'Factura' },
  { clave: 'C1', texto: 'Capa 1' },
  { clave: 'CM', texto: 'Cascada' },
  { clave: 'C2', texto: 'Capa 2' },
  { clave: 'resultado', texto: 'Resultado' },
]

const pasos = computed(() => {
  const indiceActual = PASOS.findIndex((paso) => paso.clave === props.actual)
  return PASOS.map((paso, indice) => {
    // La cascada solo aplica si se descarta el método 1; la Capa 2, solo si aplica.
    const omitido =
      (paso.clave === 'CM' && props.cascada === false) ||
      (paso.clave === 'C2' && props.cascada === true)
    let estado = 'pendiente'
    if (omitido) estado = 'omitido'
    else if (indice < indiceActual) estado = 'hecho'
    else if (indice === indiceActual) estado = 'actual'
    return { ...paso, estado, numero: indice + 1 }
  })
})
</script>

<template>
  <ol class="pasos" aria-label="Pasos del análisis">
    <li
      v-for="paso in pasos"
      :key="paso.clave"
      class="paso"
      :class="`paso--${paso.estado}`"
      :aria-current="paso.estado === 'actual' ? 'step' : undefined"
    >
      <span class="paso__numero">{{ paso.estado === 'hecho' ? '✓' : paso.numero }}</span>
      <span class="paso__texto">
        {{ paso.texto }}
        <small v-if="paso.estado === 'omitido'">No aplica</small>
      </span>
    </li>
  </ol>
</template>

<style scoped>
.pasos {
  display: flex;
  flex-wrap: wrap;
  gap: var(--espacio-2);
  margin: 0;
  padding: 0;
  list-style: none;
}

.paso {
  display: flex;
  align-items: center;
  gap: var(--espacio-2);
  padding: var(--espacio-2) var(--espacio-3);
  border: 1px solid var(--color-borde);
  border-radius: 999px;
  background: var(--color-superficie);
  font-size: 0.875rem;
  color: var(--color-texto-suave);
}

.paso__numero {
  display: inline-grid;
  place-items: center;
  width: 1.5rem;
  height: 1.5rem;
  border-radius: 50%;
  background: var(--color-fondo);
  font-family: var(--fuente-titulos);
  font-weight: 600;
  font-size: 0.75rem;
}

.paso__texto small {
  margin-left: var(--espacio-1);
  font-size: 0.75rem;
}

.paso--actual {
  border-color: var(--color-esmeralda);
  color: var(--color-bosque);
  font-weight: 600;
}

.paso--actual .paso__numero {
  background: var(--color-esmeralda);
  color: #fff;
}

.paso--hecho .paso__numero {
  background: var(--color-menta-suave);
  color: var(--color-esmeralda);
}

.paso--omitido {
  opacity: 0.55;
  text-decoration: line-through;
}
</style>
