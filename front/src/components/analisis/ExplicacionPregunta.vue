<script setup>
import { computed } from 'vue'
import { RouterLink } from 'vue-router'

import BaseDrawer from '@/components/BaseDrawer.vue'
import { citaCorta } from '@/utils/etiquetas'
import { articuloDeLey } from '@/utils/ley'

// Panel "¿Qué significa esto?": la pregunta en palabras sencillas, un ejemplo y el artículo,
// con enlace al visor de la ley cuando la cita es de la Ley Aduanera.
const props = defineProps({
  pregunta: { type: Object, required: true },
  abierto: { type: Boolean, default: false },
})
const emit = defineEmits(['cerrar'])

const cita = computed(() => props.pregunta.ayuda?.articulo ?? citaCorta(props.pregunta.fundamento))
const articulo = computed(() => articuloDeLey(cita.value))
</script>

<template>
  <BaseDrawer :abierto="abierto" titulo="¿Qué significa esto?" @cerrar="emit('cerrar')">
    <div v-if="pregunta.ayuda" class="explicacion">
      <p class="explicacion__pregunta">{{ pregunta.texto }}</p>
      <p class="explicacion__texto">{{ pregunta.ayuda.simple }}</p>
      <div v-if="pregunta.ayuda.ejemplo" class="explicacion__bloque">
        <span class="explicacion__etiqueta">Ejemplo</span>
        <p class="explicacion__ejemplo">{{ pregunta.ayuda.ejemplo }}</p>
      </div>
      <div class="explicacion__bloque explicacion__ley">
        <span class="mono explicacion__cita">{{ cita }}</span>
        <RouterLink
          v-if="articulo"
          :to="{ name: 'marco-legal', query: { art: articulo } }"
          class="explicacion__enlace"
        >
          Ver artículo en Marco legal
        </RouterLink>
      </div>
    </div>
  </BaseDrawer>
</template>

<style scoped>
.explicacion {
  display: grid;
  gap: 18px;
}

.explicacion__pregunta {
  color: var(--fg-1);
  font: var(--weight-semibold) 16px/1.45 var(--font-body);
}

.explicacion__texto {
  color: var(--fg-1);
  font-size: 15px;
  line-height: 1.65;
}

.explicacion__bloque {
  display: grid;
  gap: 4px;
  padding-top: 16px;
  border-top: 1px solid var(--border-1);
}

.explicacion__etiqueta {
  color: var(--fg-2);
  font: var(--weight-semibold) 13px var(--font-body);
}

.explicacion__ejemplo {
  color: var(--fg-2);
  font-size: 15px;
  line-height: 1.6;
}

.explicacion__ley {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
}

.explicacion__cita {
  color: var(--fg-2);
  font-size: 13px;
}

.explicacion__enlace {
  padding: 0;
  color: var(--seva-emerald-700);
  font: var(--weight-semibold) 14px var(--font-body);
  text-decoration: underline;
  text-underline-offset: 3px;
}

.explicacion__enlace:hover {
  color: var(--seva-forest-900);
}

.pregunta__pie {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding-top: 20px;
  border-top: 1px solid var(--border-1);
}

.pregunta__pie :deep(.boton) {
  margin-left: -12px;
}

.pregunta__conteo {
  color: var(--fg-2);
  font: var(--weight-medium) 13px var(--font-body);
}
</style>
