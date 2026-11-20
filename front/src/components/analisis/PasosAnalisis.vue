<script setup>
import { computed } from 'vue'

// Indicador del asistente, como el prototipo: tres pasos con una barra encima de cada uno.
// actual: 'factura' | 'C1' | 'CM' | 'C2' | 'resultado'. Capa 1, cascada y Capa 2 son el paso 2.
const props = defineProps({
  actual: { type: String, required: true },
})

const PASOS = [
  { numero: 1, texto: 'Datos de la operación', claves: ['factura'] },
  { numero: 2, texto: 'Aplicabilidad', claves: ['C1', 'CM', 'C2'] },
  { numero: 3, texto: 'Resultado', claves: ['resultado'] },
]

const pasos = computed(() => {
  const indiceActual = PASOS.findIndex((paso) => paso.claves.includes(props.actual))
  return PASOS.map((paso, indice) => {
    let estado = 'pendiente'
    if (indice < indiceActual) estado = 'hecho'
    else if (indice === indiceActual) estado = 'actual'
    return { ...paso, estado }
  })
})
</script>

<template>
  <ol class="pasos" aria-label="Pasos de la valoración">
    <li
      v-for="paso in pasos"
      :key="paso.numero"
      class="paso"
      :class="`paso--${paso.estado}`"
      :aria-current="paso.estado === 'actual' ? 'step' : undefined"
    >
      <span class="paso__barra" aria-hidden="true" />
      <span class="paso__etiqueta">
        <span class="paso__numero">{{ paso.numero }}</span>
        <span class="paso__texto">{{ paso.texto }}</span>
      </span>
    </li>
  </ol>
</template>

<style scoped>
.pasos {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: var(--space-4);
  margin: 0 0 40px;
  padding: 0;
  list-style: none;
}

.paso {
  display: grid;
  gap: var(--space-3);
}

.paso__barra {
  height: 3px;
  border-radius: 2px;
  background: var(--border-1);
}

.paso__etiqueta {
  display: flex;
  align-items: center;
  gap: 10px;
}

.paso__numero {
  display: grid;
  place-items: center;
  width: 26px;
  height: 26px;
  border: 1px solid var(--border-2);
  border-radius: 50%;
  background: var(--bg-surface);
  color: var(--fg-3);
  font: var(--weight-semibold) 12px var(--font-mono);
}

.paso__texto {
  color: var(--fg-3);
  font: var(--weight-medium) 14px var(--font-body);
}

.paso--hecho .paso__barra,
.paso--actual .paso__barra {
  background: var(--seva-emerald-600);
}

.paso--hecho .paso__numero {
  border-color: var(--seva-mint-100);
  background: var(--seva-mint-100);
  color: var(--seva-emerald-700);
}

.paso--hecho .paso__texto {
  color: var(--fg-1);
}

.paso--actual .paso__numero {
  border-color: var(--seva-emerald-600);
  background: var(--seva-emerald-600);
  color: #fff;
}

.paso--actual .paso__texto {
  color: var(--fg-1);
  font-weight: var(--weight-semibold);
}
</style>
