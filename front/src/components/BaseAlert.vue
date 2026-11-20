<script setup>
// Aviso: título accionable y breve + una oración de contexto con su artículo.
// Fondo tintado, borde y texto oscuro del mismo tono. Sin íconos (el sistema solo los usa en menús).
const props = defineProps({
  tono: {
    type: String,
    default: 'info',
    validator: (v) => ['exito', 'advertencia', 'error', 'info'].includes(v),
  },
  titulo: { type: String, default: '' },
  enLinea: { type: Boolean, default: false },
  cerrable: { type: Boolean, default: false },
})

const emit = defineEmits(['cerrar'])
</script>

<template>
  <div
    class="aviso"
    :class="[`aviso--${props.tono}`, { 'aviso--en-linea': enLinea }]"
    :role="props.tono === 'error' ? 'alert' : 'status'"
  >
    <div class="aviso__cuerpo">
      <p v-if="titulo" class="aviso__titulo">{{ titulo }}</p>
      <div v-if="$slots.default" class="aviso__texto"><slot /></div>
      <div v-if="$slots.accion" class="aviso__accion"><slot name="accion" /></div>
    </div>
    <button
      v-if="cerrable"
      type="button"
      class="aviso__cerrar"
      aria-label="Cerrar aviso"
      @click="emit('cerrar')"
    >
      ×
    </button>
  </div>
</template>

<style scoped>
.aviso {
  display: flex;
  align-items: flex-start;
  gap: var(--space-3);
  padding: 14px 16px;
  border: 1px solid;
  border-radius: var(--radius-md);
}

.aviso--en-linea {
  padding: 0;
  border: 0;
  background: transparent !important;
}

.aviso__cuerpo {
  display: grid;
  flex: 1;
  gap: 2px;
}

.aviso__titulo {
  font: var(--weight-semibold) 14px/1.4 var(--font-body);
}

.aviso__texto {
  font: var(--weight-regular) 14px/1.5 var(--font-body);
}

.aviso__accion {
  margin-top: 6px;
}

.aviso__cerrar {
  padding: 0 4px;
  border: 0;
  border-radius: 6px;
  background: transparent;
  color: inherit;
  font-size: 18px;
  line-height: 1;
  cursor: pointer;
}

.aviso--exito {
  background: var(--seva-success-bg);
  border-color: var(--seva-success-border);
  color: var(--seva-success-fg);
}

.aviso--advertencia {
  background: var(--seva-warning-bg);
  border-color: var(--seva-warning-border);
  color: var(--seva-warning-fg);
}

.aviso--error {
  background: var(--seva-error-bg);
  border-color: var(--seva-error-border);
  color: var(--seva-error-fg);
}

.aviso--info {
  background: var(--seva-info-bg);
  border-color: var(--seva-info-border);
  color: var(--seva-info-fg);
}
</style>
