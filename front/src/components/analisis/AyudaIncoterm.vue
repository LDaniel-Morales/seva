<script setup>
import { computed } from 'vue'

import BaseAlert from '@/components/BaseAlert.vue'
import { grupoIncoterm } from '@/utils/incoterms'

// Aviso de la Capa 2: qué gastos de transporte conviene tener a mano según el Incoterm.
const props = defineProps({
  incoterm: { type: String, required: true },
})

const grupo = computed(() => grupoIncoterm(props.incoterm))
</script>

<template>
  <BaseAlert v-if="grupo" tono="info" :titulo="`Incoterm ${incoterm}: ${grupo.sumar}`">
    El precio ya incluye {{ grupo.incluye }}. Deje vacío lo que no aplique: cuenta como 0.
  </BaseAlert>
</template>
