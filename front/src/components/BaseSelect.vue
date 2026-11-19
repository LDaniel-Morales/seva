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

defineProps({
  etiqueta: { type: String, required: true },
  opciones: { type: Array, required: true },
  ayuda: { type: String, default: '' },
  error: { type: String, default: '' },
  placeholder: { type: String, default: 'Seleccione una opción' },
})

const modelo = defineModel({ type: [String, Number], default: '' })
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
    <select
      :id="id"
      v-model="modelo"
      class="control control--select"
      :class="{ 'control--vacio': modelo === '' }"
      :aria-invalid="Boolean(error)"
      :aria-describedby="descritaPor || undefined"
      v-bind="delControl"
    >
      <option value="" disabled>{{ placeholder }}</option>
      <option v-for="opcion in opciones" :key="opcion.valor" :value="opcion.valor">
        {{ opcion.texto }}
      </option>
    </select>
  </BaseField>
</template>

<style scoped>
.control--select {
  padding-right: 40px;
  appearance: none;
  /* Flecha dibujada con CSS para no usar un ícono dentro del contenido. */
  background-image:
    linear-gradient(45deg, transparent 50%, var(--fg-2) 50%),
    linear-gradient(135deg, var(--fg-2) 50%, transparent 50%);
  background-position:
    calc(100% - 20px) 50%,
    calc(100% - 15px) 50%;
  background-size: 5px 5px;
  background-repeat: no-repeat;
  cursor: pointer;
}

.control--vacio {
  color: var(--fg-3);
}
</style>
