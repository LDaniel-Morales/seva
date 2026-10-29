<script setup>
import BaseField from './BaseField.vue'

defineOptions({ inheritAttrs: false })

defineProps({
  etiqueta: { type: String, required: true },
  type: { type: String, default: 'text' },
  ayuda: { type: String, default: '' },
  error: { type: String, default: '' },
})

const modelo = defineModel({ type: String, default: '' })
</script>

<template>
  <BaseField v-slot="{ id, descritaPor }" :etiqueta="etiqueta" :ayuda="ayuda" :error="error">
    <!-- Los atributos (autocomplete, required...) van al input, no al contenedor. -->
    <input
      :id="id"
      v-model="modelo"
      :type="type"
      class="control"
      :aria-invalid="Boolean(error)"
      :aria-describedby="descritaPor || undefined"
      v-bind="$attrs"
    />
  </BaseField>
</template>
