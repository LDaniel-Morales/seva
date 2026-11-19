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
  <BaseField
    v-slot="{ id, descritaPor }"
    :etiqueta="etiqueta"
    :ayuda="ayuda"
    :error="error"
    :class="atributos.class"
    :style="atributos.style"
  >
    <!-- Los atributos (autocomplete, required...) van al input, no al contenedor. -->
    <input
      :id="id"
      v-model="modelo"
      :type="type"
      class="control"
      :class="{ 'control--mono': mono || type === 'date' }"
      :aria-invalid="Boolean(error)"
      :aria-describedby="descritaPor || undefined"
      v-bind="delControl"
    />
  </BaseField>
</template>
