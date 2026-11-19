<script setup>
import BaseField from './BaseField.vue'

defineOptions({ inheritAttrs: false })

// "mono" para RFC, fracciones, folios y tipo de cambio (monoespaciada con cifras tabulares).
defineProps({
  etiqueta: { type: String, required: true },
  type: { type: String, default: 'text' },
  ayuda: { type: String, default: '' },
  error: { type: String, default: '' },
  mono: { type: Boolean, default: false },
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
      :class="{ 'control--mono': mono || type === 'date' }"
      :aria-invalid="Boolean(error)"
      :aria-describedby="descritaPor || undefined"
      v-bind="$attrs"
    />
  </BaseField>
</template>

<style scoped>
.control--mono {
  font-family: var(--font-mono);
  font-size: 14px;
  font-variant-numeric: tabular-nums;
}
</style>
