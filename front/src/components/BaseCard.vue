<script setup>
// Tarjeta del prototipo: blanca, borde fino y radio de 12 px, sin sombra.
// destacada: tinte menta · oscura: verde bosque con etiqueta menta · cita: barra esmeralda.
// Se usa poco: la mayoría del contenido va sobre la página, separado con líneas.
defineProps({
  variante: {
    type: String,
    default: 'normal',
    validator: (v) => ['normal', 'destacada', 'oscura', 'cita'].includes(v),
  },
  titulo: { type: String, default: '' },
  etiqueta: { type: String, default: '' },
  compacta: { type: Boolean, default: false },
})
</script>

<template>
  <article class="tarjeta" :class="[`tarjeta--${variante}`, { 'tarjeta--compacta': compacta }]">
    <header v-if="titulo || etiqueta" class="tarjeta__encabezado">
      <span v-if="etiqueta" class="tarjeta__etiqueta">{{ etiqueta }}</span>
      <h2 v-if="titulo" class="tarjeta__titulo">{{ titulo }}</h2>
    </header>
    <slot />
  </article>
</template>

<style scoped>
.tarjeta {
  min-width: 0;
  padding: var(--space-8);
  background: var(--bg-surface);
  border: 1px solid var(--border-1);
  border-radius: var(--radius-lg);
}

.tarjeta--compacta {
  padding: var(--space-5) var(--space-6);
}

.tarjeta--destacada {
  background: var(--bg-tint);
  border-color: var(--border-tint);
}

.tarjeta--destacada .tarjeta__titulo {
  color: var(--fg-brand);
}

.tarjeta--oscura {
  background: var(--seva-forest-900);
  border-color: transparent;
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
  font-size: 18px;
  line-height: 1.3;
  letter-spacing: -0.01em;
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
