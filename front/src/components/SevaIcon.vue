<script setup>
import { computed } from 'vue'

// Ícono de Phosphor. Solo se usa en menús y en controles de solo ícono (sistema de diseño).
// Sin "etiqueta" es decorativo y se oculta a lectores de pantalla.
const props = defineProps({
  nombre: { type: String, required: true },
  peso: { type: String, default: 'light', validator: (v) => ['light', 'bold'].includes(v) },
  tamano: { type: Number, default: 20 },
  etiqueta: { type: String, default: '' },
})

const clases = computed(() => [
  props.peso === 'bold' ? 'ph-bold' : 'ph-light',
  `ph-${props.nombre}`,
])
</script>

<template>
  <i
    class="icono"
    :class="clases"
    :style="{ fontSize: `${tamano}px` }"
    :role="etiqueta ? 'img' : undefined"
    :aria-label="etiqueta || undefined"
    :aria-hidden="etiqueta ? undefined : 'true'"
  />
</template>

<style scoped>
.icono {
  display: inline-block;
  flex-shrink: 0;
  line-height: 1;
}
</style>
