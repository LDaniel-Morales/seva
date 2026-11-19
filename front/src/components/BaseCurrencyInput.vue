<script setup>
import { computed, useAttrs } from 'vue'

import BaseField from './BaseField.vue'

defineOptions({ inheritAttrs: false })

// class y style van al contenedor del campo (para acomodarlo en la rejilla); el resto
// (autocomplete, required, inputmode…) va al control.
const atributos = useAttrs()
const delControl = computed(() =>
  Object.fromEntries(
    Object.entries(atributos).filter(([clave]) => !['class', 'style'].includes(clave)),
  ),
)

// Monto con su moneda. El monto se maneja como texto decimal (nunca como número).
// Con varias monedas, el selector va dentro del campo; con una sola, se muestra fija.
defineProps({
  etiqueta: { type: String, required: true },
  ayuda: { type: String, default: '' },
  error: { type: String, default: '' },
  monedas: { type: Array, default: () => ['USD'] },
})

const monto = defineModel({ type: String, default: '' })
const moneda = defineModel('moneda', { type: String, default: '' })

function limpiar(evento) {
  monto.value = evento.target.value.replace(/[^0-9.,]/g, '')
  evento.target.value = monto.value
}
</script>

<template>
  <BaseField
    v-slot="{ id, descritaPor }"
    :etiqueta="etiqueta"
    :ayuda="ayuda"
    :error="error"
    :class="atributos.class"
    :style="atributos.style"
  >
    <div class="caja moneda">
      <span class="moneda__signo" aria-hidden="true">$</span>
      <input
        :id="id"
        :value="monto"
        class="moneda__monto"
        inputmode="decimal"
        placeholder="0.00"
        :aria-invalid="Boolean(error)"
        :aria-describedby="descritaPor || undefined"
        v-bind="delControl"
        @input="limpiar"
      />
      <select
        v-if="monedas.length > 1"
        v-model="moneda"
        class="moneda__codigo moneda__codigo--selector"
        :aria-label="`Moneda de ${etiqueta.toLowerCase()}`"
      >
        <option v-for="codigo in monedas" :key="codigo" :value="codigo">{{ codigo }}</option>
      </select>
      <span v-else class="moneda__codigo">{{ moneda || monedas[0] }}</span>
    </div>
  </BaseField>
</template>

<style scoped>
.moneda {
  display: flex;
  align-items: center;
  overflow: hidden;
}

.moneda__signo {
  padding-left: 14px;
  color: var(--fg-2);
  font: var(--weight-medium) 15px var(--font-body);
}

.moneda__monto {
  flex: 1;
  min-width: 0;
  height: 100%;
  padding: 0 14px 0 6px;
  border: 0;
  outline: none;
  background: transparent;
  color: var(--fg-1);
  font: var(--weight-regular) 15px var(--font-mono);
  font-variant-numeric: tabular-nums;
  text-align: right;
}

.moneda__codigo {
  display: flex;
  align-self: stretch;
  align-items: center;
  padding: 0 12px;
  border: 0;
  border-left: 1px solid var(--border-1);
  background: transparent;
  color: var(--fg-2);
  font: var(--weight-semibold) 12px var(--font-mono);
  letter-spacing: 0.04em;
}

.moneda__codigo--selector {
  cursor: pointer;
}

.moneda__codigo--selector:focus-visible {
  outline: none;
  background: var(--seva-mint-50);
}
</style>
