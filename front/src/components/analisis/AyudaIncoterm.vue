<script setup>
import { computed } from 'vue'

// Texto de apoyo para la Capa 2 (docs/arbol-decision-seva.md §4.2). Qué se suma lo decide
// la base de conocimiento; aquí solo se explica al usuario qué datos le conviene tener a mano.
const props = defineProps({
  incoterm: { type: String, required: true },
})

const GRUPOS = [
  {
    incoterms: ['EXW'],
    incluye: 'Nada: la mercancía se recoge en la bodega del vendedor.',
    sumar:
      'Carga, flete interno en origen, flete internacional, seguro y gastos conexos hasta México.',
  },
  {
    incoterms: ['FCA', 'FAS', 'FOB'],
    incluye: 'La entrega al transportista o a bordo en el lugar de origen.',
    sumar: 'Flete internacional, seguro y gastos conexos hasta México.',
  },
  {
    incoterms: ['CFR', 'CPT'],
    incluye: 'El flete hasta el destino.',
    sumar: 'El seguro.',
  },
  {
    incoterms: ['CIF', 'CIP'],
    incluye: 'El flete y el seguro hasta el destino.',
    sumar: 'Normalmente nada por transporte.',
  },
  {
    incoterms: ['DAP', 'DPU', 'DDP'],
    incluye: 'La entrega en México. Se trata como CIF (supuesto SP-02).',
    sumar: 'Nada por transporte; revisa los conceptos posteriores a la llegada para restarlos.',
  },
]

const grupo = computed(() => GRUPOS.find((g) => g.incoterms.includes(props.incoterm)))
</script>

<template>
  <aside v-if="grupo" class="ayuda" aria-label="Ayuda sobre el Incoterm">
    <p class="ayuda__titulo">Incoterm {{ incoterm }}</p>
    <dl>
      <dt>El precio ya incluye</dt>
      <dd>{{ grupo.incluye }}</dd>
      <dt>Se suma al valor</dt>
      <dd>{{ grupo.sumar }}</dd>
    </dl>
    <p class="ayuda__nota">Si un concepto no aplica a tu operación, escribe 0.</p>
  </aside>
</template>

<style scoped>
.ayuda {
  padding: var(--espacio-4);
  border-left: 3px solid var(--color-menta);
  border-radius: var(--radio-control);
  background: var(--color-menta-suave);
  font-size: 0.875rem;
}

.ayuda__titulo {
  margin-bottom: var(--espacio-2);
  font-family: var(--fuente-titulos);
  font-weight: 600;
  color: var(--color-bosque);
}

dl {
  display: grid;
  grid-template-columns: max-content 1fr;
  gap: var(--espacio-1) var(--espacio-4);
  margin: 0;
}

dt {
  font-weight: 600;
}

dd {
  margin: 0;
}

.ayuda__nota {
  margin-top: var(--espacio-2);
  color: var(--color-texto-suave);
}

@media (max-width: 600px) {
  dl {
    grid-template-columns: 1fr;
  }
}
</style>
