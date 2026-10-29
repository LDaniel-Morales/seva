<script setup>
import BaseField from './BaseField.vue'

defineOptions({ inheritAttrs: false })

defineProps({
  etiqueta: { type: String, required: true },
  opciones: { type: Array, required: true },
  ayuda: { type: String, default: '' },
  error: { type: String, default: '' },
  placeholder: { type: String, default: 'Selecciona una opción' },
})

const modelo = defineModel({ type: [String, Number], default: '' })
</script>

<template>
  <BaseField v-slot="{ id, descritaPor }" :etiqueta="etiqueta" :ayuda="ayuda" :error="error">
    <select
      :id="id"
      v-model="modelo"
      class="control"
      :aria-invalid="Boolean(error)"
      :aria-describedby="descritaPor || undefined"
      v-bind="$attrs"
    >
      <option value="" disabled>{{ placeholder }}</option>
      <option v-for="opcion in opciones" :key="opcion.valor" :value="opcion.valor">
        {{ opcion.texto }}
      </option>
    </select>
  </BaseField>
</template>
