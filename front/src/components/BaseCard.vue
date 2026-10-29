<script setup>
import EyebrowLabel from './EyebrowLabel.vue'

defineProps({
  eyebrow: { type: String, default: '' },
  titulo: { type: String, default: '' },
})
</script>

<template>
  <article class="tarjeta">
    <header v-if="eyebrow || titulo" class="tarjeta__encabezado">
      <EyebrowLabel v-if="eyebrow">{{ eyebrow }}</EyebrowLabel>
      <h2 v-if="titulo">{{ titulo }}</h2>
    </header>
    <slot />
  </article>
</template>

<style scoped>
.tarjeta {
  background: var(--color-superficie);
  border: 1px solid var(--color-borde);
  border-radius: var(--radio-tarjeta);
  padding: var(--espacio-6);
}

.tarjeta__encabezado {
  display: flex;
  flex-direction: column;
  gap: var(--espacio-1);
  margin-bottom: var(--espacio-4);
}
</style>
