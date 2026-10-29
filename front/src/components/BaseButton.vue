<script setup>
defineProps({
  variante: {
    type: String,
    default: 'primario',
    validator: (valor) => ['primario', 'secundario'].includes(valor),
  },
  type: { type: String, default: 'button' },
  disabled: { type: Boolean, default: false },
})
</script>

<template>
  <button :type="type" :disabled="disabled" class="boton" :class="`boton--${variante}`">
    <slot />
  </button>
</template>

<style scoped>
.boton {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: var(--espacio-2);
  padding: var(--espacio-3) var(--espacio-6);
  border: 1px solid transparent;
  border-radius: var(--radio-control);
  font-family: var(--fuente-cuerpo);
  font-size: 0.9375rem;
  font-weight: 600;
  cursor: pointer;
  transition:
    background-color 0.15s,
    border-color 0.15s;
}

.boton:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.boton--primario {
  background: var(--color-esmeralda);
  color: #fff;
}

.boton--primario:not(:disabled):hover {
  background: var(--color-bosque);
}

.boton--secundario {
  background: var(--color-superficie);
  border-color: var(--color-borde);
  color: var(--color-bosque);
}

.boton--secundario:not(:disabled):hover {
  border-color: var(--color-esmeralda);
}
</style>
