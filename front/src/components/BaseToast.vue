<script setup>
import { useAvisosStore } from '@/stores/avisos'

// Aviso temporal abajo al centro. La región aria-live existe siempre para que se anuncie.
const avisos = useAvisosStore()
</script>

<template>
  <div class="aviso-temporal" aria-live="polite" role="status">
    <p v-if="avisos.texto" class="aviso-temporal__caja">{{ avisos.texto }}</p>
  </div>
</template>

<style scoped>
.aviso-temporal {
  position: fixed;
  bottom: 28px;
  left: 50%;
  z-index: 70;
  transform: translateX(-50%);
  pointer-events: none;
}

.aviso-temporal__caja {
  padding: 12px 20px;
  border-radius: var(--radius-md);
  background: var(--seva-forest-900);
  box-shadow: var(--shadow-raised);
  color: #f0fdf7;
  font: var(--weight-medium) 14px/1.4 var(--font-body);
  white-space: nowrap;
}
</style>
