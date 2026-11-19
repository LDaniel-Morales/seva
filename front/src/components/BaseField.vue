<script setup>
import { computed, useId } from 'vue'

// Contenedor de un campo: etiqueta, control (slot), y debajo la ayuda o, si hay, el error.
// El control usa la clase "control"; los controles compuestos (moneda) usan "caja".
const props = defineProps({
  etiqueta: { type: String, required: true },
  ayuda: { type: String, default: '' },
  error: { type: String, default: '' },
})

const id = useId()
const descritaPor = computed(() => {
  if (props.error) return `${id}-error`
  return props.ayuda ? `${id}-ayuda` : ''
})
</script>

<template>
  <div class="campo" :class="{ 'campo--error': error }">
    <label :for="id" class="campo__etiqueta">{{ etiqueta }}</label>
    <slot :id="id" :descrita-por="descritaPor" />
    <p v-if="error" :id="`${id}-error`" class="campo__error">{{ error }}</p>
    <p v-else-if="ayuda" :id="`${id}-ayuda`" class="campo__ayuda">{{ ayuda }}</p>
  </div>
</template>

<style scoped>
.campo {
  display: grid;
  align-content: start;
  gap: 6px;
  min-width: 0;
}

.campo__etiqueta {
  font: var(--weight-medium) 14px/1.4 var(--font-body);
  color: var(--fg-1);
}

.campo__ayuda,
.campo__error {
  font: var(--weight-regular) 13px/1.4 var(--font-body);
}

.campo__ayuda {
  color: var(--fg-2);
}

.campo__error {
  color: var(--seva-error-fg);
}

.campo :deep(.control),
.campo :deep(.caja) {
  width: 100%;
  height: 44px;
  border: 1px solid var(--border-2);
  border-radius: var(--radius-sm);
  background: var(--bg-surface);
  color: var(--fg-1);
  transition:
    box-shadow var(--dur-fast),
    border-color var(--dur-fast);
}

.campo :deep(.control) {
  padding: 0 14px;
  font: var(--weight-regular) 15px var(--font-body);
}

.campo :deep(.control--mono) {
  font: var(--weight-medium) 15px var(--font-mono);
  font-variant-numeric: tabular-nums;
}

.campo :deep(.control:focus),
.campo :deep(.caja:focus-within) {
  border-color: var(--seva-emerald-600);
  outline: none;
  box-shadow: var(--focus-ring);
}

.campo :deep(.control:disabled) {
  background: var(--seva-slate-100);
}

.campo--error :deep(.control),
.campo--error :deep(.caja) {
  border-color: var(--seva-error-icon);
}

.campo--error :deep(.control:focus),
.campo--error :deep(.caja:focus-within) {
  box-shadow: 0 0 0 3px rgb(176 65 65 / 0.2);
}
</style>
