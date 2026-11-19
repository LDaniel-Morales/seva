<script setup>
// Etiqueta en mayúsculas espaciadas que encabeza secciones: "Paso 2 de 3 • Aplicabilidad".
defineProps({
  barra: { type: Boolean, default: false },
  tono: { type: String, default: 'claro', validator: (v) => ['claro', 'oscuro'].includes(v) },
  tamano: { type: String, default: 'md', validator: (v) => ['sm', 'md'].includes(v) },
})
</script>

<template>
  <span class="eyebrow" :class="[`eyebrow--${tono}`, `eyebrow--${tamano}`]">
    <span v-if="barra" class="eyebrow__barra" aria-hidden="true" />
    <span><slot /></span>
  </span>
</template>

<style scoped>
.eyebrow {
  display: inline-flex;
  align-items: center;
  gap: var(--space-3);
  font: var(--weight-semibold) var(--text-eyebrow) / 1.2 var(--font-body);
  letter-spacing: var(--tracking-eyebrow);
  text-transform: uppercase;
  color: var(--fg-accent);
}

.eyebrow--sm {
  font-size: 11px;
}

.eyebrow--oscuro {
  color: var(--fg-accent-on-dark);
}

.eyebrow__barra {
  flex-shrink: 0;
  width: 28px;
  height: 2px;
  background: currentColor;
}
</style>
