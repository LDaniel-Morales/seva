<script setup>
import BaseButton from '@/components/BaseButton.vue'
import { METODOS } from '@/utils/etiquetas'
import ListaRespuestas from './ListaRespuestas.vue'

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

    <ListaRespuestas
      :filas="filas"
      editable
      :ocupado="ocupado"
      @cambiar="(hecho) => emit('cambiar', hecho)"
    />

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

.revision__acciones {
  display: flex;
  justify-content: flex-end;
}
</style>
