<script setup>
import BaseButton from '@/components/BaseButton.vue'
import { METODOS } from '@/utils/etiquetas'

// "Respuestas registradas" (prototipo): al terminar la aplicabilidad, el agente revisa sus
// respuestas y puede cambiar cualquiera antes de seguir.
defineProps({
  filas: { type: Array, required: true },
  metodo: { type: Number, default: null },
  // Texto del botón: "Ver resultado" o, si aplica el método 1, "Continuar con el cálculo".
  accion: { type: String, default: 'Ver resultado' },
  ocupado: { type: Boolean, default: false },
})
const emit = defineEmits(['cambiar', 'continuar'])
</script>

<template>
  <div class="revision">
    <div class="revision__encabezado">
      <h2>Respuestas registradas</h2>
      <p v-if="metodo" class="revision__texto">
        Con estas respuestas, SEVA determina el método {{ metodo }}, {{ METODOS[metodo] }}. Puede
        cambiar cualquier respuesta antes de continuar.
      </p>
    </div>

    <div class="revision__lista">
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
          type="button"
          class="fila__cambiar"
          :disabled="ocupado"
          @click="emit('cambiar', fila.hecho)"
        >
          Cambiar<span class="solo-lectores">: {{ fila.pregunta }}</span>
        </button>
      </div>
    </div>

    <div class="revision__acciones">
      <BaseButton :disabled="ocupado" @click="emit('continuar')">{{ accion }}</BaseButton>
    </div>
  </div>
</template>

<style scoped>
.revision {
  display: grid;
  gap: 22px;
}

.revision__encabezado {
  display: grid;
  gap: 8px;
}

.revision__encabezado h2 {
  font-size: 24px;
}

.revision__texto {
  color: var(--fg-2);
}

.revision__lista {
  border-top: 1px solid var(--border-1);
}

.fila {
  display: grid;
  grid-template-columns: 44px minmax(0, 1fr) 88px 150px 72px;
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

.revision__acciones {
  display: flex;
  justify-content: flex-end;
}

@media (max-width: 760px) {
  .fila {
    grid-template-columns: 36px minmax(0, 1fr) auto;
  }

  .fila__articulo {
    display: none;
  }
}
</style>
