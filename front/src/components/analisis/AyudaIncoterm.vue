<script setup>
import { computed } from 'vue'

import BaseAlert from '@/components/BaseAlert.vue'

// Texto de apoyo para la Capa 2 (docs/arbol-decision-seva.md §4.2). Qué se suma lo decide
// la base de conocimiento; aquí solo se explica al usuario qué datos le conviene tener a mano.
const props = defineProps({
  incoterm: { type: String, required: true },
})

const GRUPOS = [
  {
    incoterms: ['EXW'],
    incluye: 'nada: la mercancía se recoge en la bodega del vendedor.',
    sumar: 'se suman carga, flete en origen, flete internacional, seguro y gastos conexos.',
  },
  {
    incoterms: ['FCA', 'FAS', 'FOB'],
    incluye: 'la entrega al transportista o a bordo en origen.',
    sumar: 'se suman flete internacional, seguro y gastos conexos.',
  },
  {
    incoterms: ['CFR', 'CPT'],
    incluye: 'el flete hasta el destino.',
    sumar: 'se suma el seguro.',
  },
  {
    incoterms: ['CIF', 'CIP'],
    incluye: 'el flete y el seguro hasta el destino.',
    sumar: 'normalmente no se suma transporte.',
  },
  {
    incoterms: ['DAP', 'DPU', 'DDP'],
    incluye: 'la entrega en México; se trata como CIF.',
    sumar: 'no se suma transporte (SP-02).',
  },
]

const grupo = computed(() => GRUPOS.find((g) => g.incoterms.includes(props.incoterm)))
</script>

<template>
  <BaseAlert
    v-if="grupo"
    tono="info"
    :titulo="`Incoterm ${incoterm}: ${grupo.sumar.replace(/\.$/, '')}`"
  >
    El precio ya incluye {{ grupo.incluye }} Si un concepto no aplica, escriba 0.
  </BaseAlert>
</template>
