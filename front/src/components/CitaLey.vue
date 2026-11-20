<script setup>
import { computed } from 'vue'
import { RouterLink } from 'vue-router'

import { articuloDeLey } from '@/utils/ley'

// Cita legal en monoespaciada. Si es de la Ley Aduanera, enlaza al artículo en Marco legal.
const props = defineProps({
  cita: { type: String, default: '' },
  // Fundamento completo, para el título al pasar el cursor.
  completo: { type: String, default: '' },
})

const articulo = computed(() => articuloDeLey(props.cita))
</script>

<template>
  <RouterLink
    v-if="articulo"
    :to="{ name: 'marco-legal', query: { art: articulo } }"
    class="mono cita cita--enlace"
    :title="completo || `Ver el art. ${articulo} en Marco legal`"
  >
    {{ cita }}
  </RouterLink>
  <span v-else class="mono cita" :title="completo || undefined">{{ cita }}</span>
</template>

<style scoped>
.cita {
  color: var(--fg-2);
  font-size: 12px;
  white-space: nowrap;
}

.cita--enlace {
  text-decoration: underline;
  text-decoration-color: var(--border-2);
  text-underline-offset: 3px;
}

.cita--enlace:hover {
  color: var(--seva-emerald-700);
  text-decoration-color: currentColor;
}
</style>
