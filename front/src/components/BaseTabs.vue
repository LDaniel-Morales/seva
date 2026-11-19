<script setup>
import { nextTick, ref, useId } from 'vue'

// Pestañas con subrayado esmeralda. El contenido de la activa va en el slot, dentro del tabpanel.
// Flechas izquierda/derecha, Inicio y Fin mueven la selección (patrón ARIA de pestañas).
const props = defineProps({
  pestanas: { type: Array, required: true }, // [{ id, texto }]
  etiqueta: { type: String, required: true },
})

const activa = defineModel({ type: String, required: true })
const id = useId()
const botones = ref([])

async function mover(evento, indice) {
  const total = props.pestanas.length
  const destino = {
    ArrowRight: (indice + 1) % total,
    ArrowLeft: (indice - 1 + total) % total,
    Home: 0,
    End: total - 1,
  }[evento.key]
  if (destino === undefined) return
  evento.preventDefault()
  activa.value = props.pestanas[destino].id
  await nextTick()
  botones.value[destino]?.focus()
}
</script>

<template>
  <div class="pestanas">
    <div class="pestanas__lista" role="tablist" :aria-label="etiqueta">
      <button
        v-for="(pestana, indice) in pestanas"
        :id="`${id}-${pestana.id}`"
        :key="pestana.id"
        ref="botones"
        type="button"
        role="tab"
        class="pestanas__pestana"
        :class="{ 'pestanas__pestana--activa': activa === pestana.id }"
        :aria-selected="activa === pestana.id"
        :aria-controls="`${id}-panel`"
        :tabindex="activa === pestana.id ? 0 : -1"
        @click="activa = pestana.id"
        @keydown="mover($event, indice)"
      >
        {{ pestana.texto }}
      </button>
    </div>
    <div
      :id="`${id}-panel`"
      class="pestanas__panel"
      role="tabpanel"
      :aria-labelledby="`${id}-${activa}`"
      tabindex="0"
    >
      <slot :activa="activa" />
    </div>
  </div>
</template>

<style scoped>
.pestanas__lista {
  display: flex;
  gap: var(--space-6);
  border-bottom: 1px solid var(--border-1);
  overflow-x: auto;
}

.pestanas__pestana {
  margin-bottom: -1px;
  padding: 10px 2px 12px;
  border: 0;
  border-bottom: 2px solid transparent;
  background: transparent;
  color: var(--fg-2);
  font: var(--weight-medium) 14px var(--font-body);
  white-space: nowrap;
  cursor: pointer;
  transition:
    color var(--dur-fast),
    border-color var(--dur-fast);
}

.pestanas__pestana:hover {
  color: var(--fg-1);
}

.pestanas__pestana--activa {
  border-bottom-color: var(--seva-emerald-600);
  color: var(--seva-forest-900);
  font-weight: var(--weight-semibold);
}

.pestanas__panel {
  padding-top: var(--space-6);
}

.pestanas__panel:focus-visible {
  border-radius: var(--radius-sm);
}
</style>
