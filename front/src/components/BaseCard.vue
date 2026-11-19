<script setup>
import EyebrowLabel from './EyebrowLabel.vue'

// Tarjeta del sistema de diseño.
// normal: blanca con borde fino · destacada: tinte menta · oscura: verde bosque con etiqueta menta
// cita: barra esmeralda a la izquierda (preguntas y citas legales).
const props = defineProps({
  variante: {
    type: String,
    default: 'normal',
    validator: (v) => ['normal', 'destacada', 'oscura', 'cita'].includes(v),
  },
  eyebrow: { type: String, default: '' },
  titulo: { type: String, default: '' },
  etiqueta: { type: String, default: '' },
  compacta: { type: Boolean, default: false },
})
</script>

<template>
  <article class="tarjeta" :class="[`tarjeta--${variante}`, { 'tarjeta--compacta': compacta }]">
    <header v-if="eyebrow || titulo || etiqueta" class="tarjeta__encabezado">
      <span v-if="etiqueta" class="tarjeta__etiqueta">{{ etiqueta }}</span>
      <EyebrowLabel v-if="eyebrow" :tono="props.variante === 'oscura' ? 'oscuro' : 'claro'">
        {{ eyebrow }}
      </EyebrowLabel>
      <h2 v-if="titulo" class="tarjeta__titulo">{{ titulo }}</h2>
    </header>
    <slot />
  </article>
</template>

<style scoped>
.tarjeta {
  min-width: 0;
  padding: 28px;
  background: var(--bg-surface);
  border: 1px solid var(--border-1);
  border-radius: var(--radius-lg);
  box-shadow: var(--shadow-card);
}

.tarjeta--compacta {
  padding: var(--space-6);
}

.tarjeta--destacada {
  background: var(--bg-tint);
  border-color: var(--border-tint);
  box-shadow: none;
}

.tarjeta--destacada .tarjeta__titulo {
  color: var(--fg-brand);
}

.tarjeta--oscura {
  background: var(--seva-forest-900);
  border-color: transparent;
  box-shadow: none;
  color: #d3e9df;
}

.tarjeta--oscura .tarjeta__titulo {
  color: #fff;
}

.tarjeta--cita {
  border-left: var(--bar-quote) solid var(--seva-emerald-600);
}

.tarjeta__encabezado {
  display: flex;
  flex-direction: column;
  align-items: flex-start;
  gap: var(--space-2);
  margin-bottom: var(--space-4);
}

.tarjeta__titulo {
  font-size: var(--text-h3);
  line-height: var(--lh-h3);
}

.tarjeta__etiqueta {
  padding: 4px 10px;
  border-radius: var(--radius-pill);
  background: var(--seva-mint-400);
  color: var(--seva-forest-900);
  font: var(--weight-bold) 11px/1.3 var(--font-body);
  letter-spacing: 0.1em;
  text-transform: uppercase;
}
</style>
