<script setup>
// Píldora: sólida (esmeralda), suave (gris), menta (sobre oscuro), contorno, y los tonos de estado
// exito (Concluida, Activo), info (Borrador) y error (Inactivo).
defineProps({
  variante: {
    type: String,
    default: 'suave',
    validator: (v) =>
      ['solida', 'suave', 'menta', 'contorno', 'exito', 'info', 'error'].includes(v),
  },
  mono: { type: Boolean, default: false },
})
</script>

<template>
  <span class="pildora" :class="[`pildora--${variante}`, { mono }]"><slot /></span>
</template>

<style scoped>
.pildora {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 3px 10px;
  border: 1px solid transparent;
  border-radius: var(--radius-pill);
  font: var(--weight-medium) 13px/1.3 var(--font-body);
  white-space: nowrap;
}

.pildora.mono {
  font-family: var(--font-mono);
  font-size: 12px;
}

.pildora--solida,
.pildora--menta {
  font-size: 11px;
  font-weight: var(--weight-semibold);
  letter-spacing: 0.08em;
  text-transform: uppercase;
}

.pildora--solida {
  background: var(--seva-emerald-700);
  color: #fff;
}

.pildora--menta {
  background: var(--seva-mint-400);
  color: var(--seva-forest-900);
  font-weight: var(--weight-bold);
}

.pildora--suave {
  background: var(--bg-pill-soft);
  color: var(--fg-2);
}

.pildora--contorno {
  border-color: var(--border-tint);
  color: var(--fg-accent);
}

.pildora--exito {
  background: var(--seva-success-bg);
  border-color: var(--seva-success-border);
  color: var(--seva-success-fg);
}

.pildora--info {
  background: var(--seva-info-bg);
  border-color: var(--seva-info-border);
  color: var(--seva-info-fg);
}

.pildora--error {
  background: var(--seva-error-bg);
  border-color: var(--seva-error-border);
  color: var(--seva-error-fg);
}
</style>
