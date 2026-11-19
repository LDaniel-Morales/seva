<script setup>
import SevaIcon from './SevaIcon.vue'

// Botón del sistema de diseño: primario (verde bosque), secundario (contorno esmeralda) o fantasma.
defineProps({
  variante: {
    type: String,
    default: 'primario',
    validator: (valor) => ['primario', 'secundario', 'fantasma', 'peligro'].includes(valor),
  },
  tamano: { type: String, default: 'md', validator: (v) => ['sm', 'md', 'lg'].includes(v) },
  icono: { type: String, default: '' },
  iconoDerecha: { type: String, default: '' },
  bloque: { type: Boolean, default: false },
  type: { type: String, default: 'button' },
  disabled: { type: Boolean, default: false },
})
</script>

<template>
  <button
    :type="type"
    :disabled="disabled"
    class="boton"
    :class="[`boton--${variante}`, `boton--${tamano}`, { 'boton--bloque': bloque }]"
  >
    <SevaIcon v-if="icono" :nombre="icono" peso="bold" :tamano="16" />
    <slot />
    <SevaIcon v-if="iconoDerecha" :nombre="iconoDerecha" peso="bold" :tamano="16" />
  </button>
</template>

<style scoped>
.boton {
  display: inline-flex;
  flex-shrink: 0;
  align-items: center;
  justify-content: center;
  gap: var(--space-2);
  height: 42px;
  padding: 0 18px;
  border: 1.5px solid transparent;
  border-radius: var(--radius-md);
  font: var(--weight-semibold) 15px/1 var(--font-body);
  white-space: nowrap;
  cursor: pointer;
  transition:
    background var(--dur-fast) var(--ease-standard),
    border-color var(--dur-fast) var(--ease-standard),
    box-shadow var(--dur-fast);
}

.boton:not(:disabled):active {
  transform: translateY(1px);
}

.boton--sm {
  height: 34px;
  padding: 0 14px;
  border-radius: 10px;
  font-size: 14px;
}

.boton--lg {
  height: 52px;
  padding: 0 24px;
  font-size: 16px;
}

.boton--bloque {
  display: flex;
  width: 100%;
}

.boton--primario {
  background: var(--seva-forest-900);
  color: #fff;
}

.boton--primario:not(:disabled):hover {
  background: var(--seva-forest-800);
}

.boton--secundario {
  background: transparent;
  border-color: var(--seva-emerald-600);
  color: var(--seva-emerald-700);
}

.boton--secundario:not(:disabled):hover {
  background: var(--seva-mint-50);
}

.boton--fantasma {
  background: transparent;
  color: var(--fg-1);
}

.boton--fantasma:not(:disabled):hover {
  background: var(--seva-slate-100);
}

.boton--peligro {
  background: var(--seva-error-icon);
  color: #fff;
}

.boton--peligro:not(:disabled):hover {
  background: var(--seva-error-fg);
}

.boton:disabled {
  background: transparent;
  border-color: transparent;
  color: var(--seva-slate-400);
  cursor: not-allowed;
}

.boton--primario:disabled,
.boton--peligro:disabled {
  background: var(--seva-slate-200);
}

.boton--secundario:disabled {
  border-color: var(--seva-slate-200);
}
</style>
