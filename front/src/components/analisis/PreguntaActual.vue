<script setup>
import { computed, ref, watch } from 'vue'
import { RouterLink } from 'vue-router'

import BaseButton from '@/components/BaseButton.vue'
import BaseDrawer from '@/components/BaseDrawer.vue'
import BaseInput from '@/components/BaseInput.vue'
import BaseOptions from '@/components/BaseOptions.vue'
import { citaCorta, opcionesDe } from '@/utils/etiquetas'
import { articuloDeLey } from '@/utils/ley'
import { normalizarMonto } from '@/utils/montos'
import SupuestosVinculacion from './SupuestosVinculacion.vue'

// Una pregunta a la vez, como el prototipo: ruta, pregunta, artículo, ayuda y respuesta.
// "valor" es la respuesta que ya tenía (al corregir), para marcarla.
const props = defineProps({
  pregunta: { type: Object, required: true },
  valor: { type: [Boolean, String, Array, Number], default: null },
  ruta: { type: String, default: '' },
  conteo: { type: String, default: '' },
  ocupado: { type: Boolean, default: false },
  hayAnterior: { type: Boolean, default: false },
})
const emit = defineEmits(['responder', 'anterior'])

const seleccion = ref([])
const explicando = ref(false)
const cita = computed(() => props.pregunta.ayuda?.articulo ?? citaCorta(props.pregunta.fundamento))
const articulo = computed(() => articuloDeLey(cita.value))
const texto = ref('')

watch(
  () => [props.pregunta.hecho, props.valor],
  () => {
    seleccion.value = Array.isArray(props.valor) ? [...props.valor] : []
    texto.value = typeof props.valor === 'string' ? props.valor : ''
  },
  { immediate: true },
)

function responderTexto() {
  const valor = props.pregunta.tipo === 'decimal' ? normalizarMonto(texto.value) : texto.value
  if (valor) emit('responder', valor)
}
</script>

<template>
  <div class="pregunta">
    <p v-if="ruta" class="pregunta__ruta">{{ ruta }}</p>
    <h2 class="pregunta__texto">{{ pregunta.texto }}</h2>
    <div class="pregunta__apoyo">
      <span class="mono pregunta__cita">{{ cita }}</span>
      <p v-if="pregunta.ayuda" class="pregunta__ayuda">{{ pregunta.ayuda.simple }}</p>
    </div>

    <div v-if="pregunta.tipo === 'bool'" class="pregunta__si-no">
      <button
        v-for="opcion in [
          { valor: true, texto: 'Sí' },
          { valor: false, texto: 'No' },
        ]"
        :key="opcion.texto"
        type="button"
        class="respuesta"
        :class="{ 'respuesta--elegida': valor === opcion.valor }"
        :aria-pressed="valor === opcion.valor"
        :disabled="ocupado"
        @click="emit('responder', opcion.valor)"
      >
        {{ opcion.texto }}
      </button>
    </div>

    <div v-else-if="pregunta.tipo === 'enum'" class="pregunta__opciones">
      <button
        v-for="opcion in opcionesDe(pregunta.hecho, pregunta.dominio)"
        :key="opcion.valor"
        type="button"
        class="respuesta respuesta--opcion"
        :class="{ 'respuesta--elegida': valor === opcion.valor }"
        :aria-pressed="valor === opcion.valor"
        :disabled="ocupado"
        @click="emit('responder', opcion.valor)"
      >
        {{ opcion.texto }}
      </button>
    </div>

    <SupuestosVinculacion
      v-else-if="pregunta.hecho === 'vinculacion_supuestos'"
      :pregunta="pregunta"
      :valor="Array.isArray(valor) ? valor : null"
      :ocupado="ocupado"
      @responder="emit('responder', $event)"
    />

    <form
      v-else-if="pregunta.tipo === 'lista'"
      class="pregunta__lista"
      @submit.prevent="emit('responder', seleccion)"
    >
      <BaseOptions
        v-model="seleccion"
        tipo="checkbox"
        :etiqueta="pregunta.texto"
        :opciones="opcionesDe(pregunta.hecho, pregunta.dominio ?? [])"
      />
      <div>
        <BaseButton type="submit" :disabled="ocupado">Continuar</BaseButton>
      </div>
    </form>

    <form v-else class="pregunta__lista" @submit.prevent="responderTexto">
      <BaseInput
        v-model="texto"
        :etiqueta="pregunta.texto"
        :mono="pregunta.tipo === 'decimal'"
        :type="pregunta.tipo === 'fecha' ? 'date' : 'text'"
      />
      <div>
        <BaseButton type="submit" :disabled="ocupado">Continuar</BaseButton>
      </div>
    </form>

    <div class="pregunta__estado">
      <button
        v-if="pregunta.ayuda"
        type="button"
        class="pregunta__explicar"
        @click="explicando = true"
      >
        ¿Qué significa esto?
      </button>
      <span role="status">{{ ocupado ? 'Evaluando reglas…' : '' }}</span>
    </div>

    <div class="pregunta__pie">
      <BaseButton
        variante="fantasma"
        tamano="sm"
        :disabled="!hayAnterior"
        @click="emit('anterior')"
      >
        Pregunta anterior
      </BaseButton>
      <span class="pregunta__conteo">{{ conteo }}</span>
    </div>

    <BaseDrawer :abierto="explicando" titulo="¿Qué significa esto?" @cerrar="explicando = false">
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
  </div>
</template>

<style scoped>
.pregunta {
  display: grid;
  gap: 22px;
}

.pregunta__ruta {
  color: var(--fg-2);
  font: var(--weight-medium) 13px var(--font-body);
}

.pregunta__texto {
  max-width: 640px;
  font-size: 28px;
  line-height: 1.25;
  text-wrap: pretty;
}

.pregunta__apoyo {
  display: grid;
  gap: 10px;
  max-width: 620px;
}

.pregunta__cita {
  justify-self: start;
  padding: 4px 10px;
  border-radius: var(--radius-pill);
  background: var(--seva-slate-100);
  color: var(--fg-2);
  font-size: 13px;
}

.pregunta__ayuda {
  color: var(--fg-2);
}

.pregunta__si-no {
  display: flex;
  gap: var(--space-3);
  margin-top: 6px;
}

.pregunta__opciones {
  display: grid;
  gap: 10px;
  max-width: 520px;
}

.respuesta {
  width: 168px;
  height: 52px;
  border: 1px solid var(--border-2);
  border-radius: var(--radius-md);
  background: var(--bg-surface);
  color: var(--fg-1);
  font: var(--weight-semibold) 16px var(--font-body);
  cursor: pointer;
  transition:
    background var(--dur-fast),
    border-color var(--dur-fast);
}

.respuesta:not(:disabled):hover {
  border-color: var(--seva-emerald-600);
}

.respuesta--opcion {
  width: 100%;
  height: auto;
  padding: 14px 16px;
  font-size: 15px;
  font-weight: var(--weight-medium);
  text-align: left;
}

.respuesta--elegida {
  border: 2px solid var(--seva-emerald-600);
  background: var(--seva-mint-50);
  color: var(--seva-forest-900);
}

.respuesta:disabled {
  cursor: not-allowed;
  opacity: 0.6;
}

.pregunta__lista {
  display: grid;
  gap: var(--space-5);
  max-width: 620px;
}

.pregunta__lista :deep(legend) {
  position: absolute;
  width: 1px;
  height: 1px;
  overflow: hidden;
  clip-path: inset(50%);
}

.pregunta__estado {
  display: flex;
  align-items: center;
  gap: 16px;
  min-height: 24px;
  color: var(--fg-2);
  font-size: 14px;
}

.pregunta__explicar,
.explicacion__enlace {
  padding: 0;
  border: 0;
  background: transparent;
  color: var(--seva-emerald-700);
  font: var(--weight-medium) 14px var(--font-body);
  text-decoration: underline;
  text-underline-offset: 3px;
  cursor: pointer;
}

.pregunta__explicar:hover,
.explicacion__enlace:hover {
  color: var(--seva-forest-900);
}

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
  font-weight: var(--weight-semibold);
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
