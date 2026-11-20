<script setup>
// Respuestas de aplicabilidad: filtro, pregunta, respuesta y artículo; la que descarta, en rojo.
// "editable" agrega "Cambiar" (revisión del asistente); en el detalle es solo lectura.
defineProps({
  filas: { type: Array, required: true },
  editable: { type: Boolean, default: false },
  ocupado: { type: Boolean, default: false },
})
const emit = defineEmits(['cambiar'])
</script>

<template>
  <div class="respuestas" :class="{ 'respuestas--editable': editable }">
    <div
      v-for="fila in filas"
      :key="fila.hecho"
      class="fila"
      :class="{ 'fila--descarta': fila.descarta }"
    >
      <span class="mono fila__id">{{ fila.id }}</span>
      <span class="fila__pregunta">{{ fila.pregunta }}</span>
      <span class="fila__respuesta">{{ fila.respuesta }}</span>
      <span class="mono fila__articulo">{{ fila.articulo }}</span>
      <button
        v-if="editable"
        type="button"
        class="fila__cambiar"
        :disabled="ocupado"
        @click="emit('cambiar', fila.hecho)"
      >
        Cambiar<span class="solo-lectores">: {{ fila.pregunta }}</span>
      </button>
    </div>
  </div>
</template>

<style scoped>
.respuestas {
  border-top: 1px solid var(--border-1);
}

.fila {
  display: grid;
  grid-template-columns: 44px minmax(0, 1fr) 88px 150px;
  gap: 14px;
  align-items: baseline;
  padding: 14px 0;
  border-bottom: 1px solid var(--border-1);
}

.fila__id,
.fila__articulo {
  color: var(--fg-2);
  font-size: 12px;
}

.fila__id {
  font-size: 13px;
}

.fila__pregunta {
  font-size: 15px;
}

.fila__respuesta {
  font-weight: var(--weight-semibold);
}

.fila--descarta .fila__respuesta {
  color: var(--seva-error-fg);
}

.fila__cambiar {
  justify-self: end;
  padding: 0;
  border: 0;
  background: transparent;
  color: var(--seva-emerald-700);
  font: var(--weight-semibold) 14px var(--font-body);
  text-decoration: underline;
  text-underline-offset: 3px;
  cursor: pointer;
}

.fila__cambiar:disabled {
  cursor: not-allowed;
  opacity: 0.6;
}

.respuestas--editable .fila {
  grid-template-columns: 44px minmax(0, 1fr) 88px 150px 72px;
}

@media (max-width: 760px) {
  .fila {
    grid-template-columns: 36px minmax(0, 1fr) auto;
  }

  .respuestas--editable .fila {
    grid-template-columns: 36px minmax(0, 1fr) auto auto;
  }

  .fila__articulo {
    display: none;
  }
}
</style>
