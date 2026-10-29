<script setup>
import { useId } from 'vue'

defineProps({
  etiqueta: { type: String, required: true },
  type: { type: String, default: 'text' },
})

const modelo = defineModel({ type: String, default: '' })
const id = useId()
</script>

<template>
  <div class="campo">
    <label :for="id" class="campo__etiqueta">{{ etiqueta }}</label>
    <input :id="id" v-model="modelo" :type="type" class="campo__control" v-bind="$attrs" />
  </div>
</template>

<script>
// Los atributos (autocomplete, required...) van al input, no al contenedor.
export default { inheritAttrs: false }
</script>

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

.campo__control {
  padding: var(--espacio-3) var(--espacio-4);
  border: 1px solid var(--color-borde);
  border-radius: var(--radio-control);
  background: var(--color-superficie);
  font: inherit;
  color: var(--color-texto);
}

.campo__control:focus {
  border-color: var(--color-esmeralda);
  outline: none;
  box-shadow: 0 0 0 3px rgb(52 211 153 / 0.25);
}
</style>
