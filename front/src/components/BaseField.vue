<script setup>
import { useId } from 'vue'

// Contenedor de un campo: etiqueta, control (slot), ayuda y error enlazados por id.
defineProps({
  etiqueta: { type: String, required: true },
  ayuda: { type: String, default: '' },
  error: { type: String, default: '' },
})

const id = useId()
</script>

<template>
  <div class="campo" :class="{ 'campo--error': error }">
    <label :for="id" class="campo__etiqueta">{{ etiqueta }}</label>
    <slot
      :id="id"
      :descrita-por="[ayuda && `${id}-ayuda`, error && `${id}-error`].filter(Boolean).join(' ')"
    />
    <p v-if="ayuda" :id="`${id}-ayuda`" class="campo__ayuda">{{ ayuda }}</p>
    <p v-if="error" :id="`${id}-error`" class="campo__error">{{ error }}</p>
  </div>
</template>

<style scoped>
.campo {
  display: flex;
  flex-direction: column;
  gap: var(--espacio-1);
}

.campo__etiqueta {
  font-size: 0.875rem;
  font-weight: 600;
  color: var(--color-texto);
}

.campo__ayuda,
.campo__error {
  font-size: 0.8125rem;
}

.campo__ayuda {
  color: var(--color-texto-suave);
}

.campo__error {
  color: var(--color-error);
}

.campo :deep(.control) {
  width: 100%;
  padding: var(--espacio-3) var(--espacio-4);
  border: 1px solid var(--color-borde);
  border-radius: var(--radio-control);
  background: var(--color-superficie);
  font: inherit;
  color: var(--color-texto);
}

.campo :deep(.control:focus) {
  border-color: var(--color-esmeralda);
  outline: none;
  box-shadow: 0 0 0 3px rgb(52 211 153 / 0.25);
}

.campo--error :deep(.control) {
  border-color: var(--color-error);
}
</style>
