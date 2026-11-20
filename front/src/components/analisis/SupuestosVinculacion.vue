<script setup>
import { computed, ref, watch } from 'vue'

import BaseButton from '@/components/BaseButton.vue'
import { opcionesDe } from '@/utils/etiquetas'

// F4 · Vinculación (art. 68 LA): los ocho supuestos más "Ninguno", que excluye a los demás.
// La respuesta es la lista de supuestos marcados; "Ninguno" se envía como lista vacía.
const props = defineProps({
  pregunta: { type: Object, required: true },
  // Respuesta previa al corregir: lista (vacía = "Ninguno") o null si no se ha contestado.
  valor: { type: Array, default: null },
  ocupado: { type: Boolean, default: false },
})
const emit = defineEmits(['responder'])

const ROMANOS = ['I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X']

const marcados = ref([])
const ninguno = ref(false)

watch(
  () => props.valor,
  (valor) => {
    marcados.value = valor ? [...valor] : []
    ninguno.value = Array.isArray(valor) && valor.length === 0
  },
  { immediate: true },
)

const opciones = computed(() =>
  opcionesDe(props.pregunta.hecho, props.pregunta.dominio ?? []).map((o, i) => ({
    ...o,
    numero: `${ROMANOS[i] ?? i + 1}.`,
  })),
)

const listo = computed(() => ninguno.value || marcados.value.length > 0)
const mensaje = computed(() => {
  if (ninguno.value) return 'Comprador y vendedor no están vinculados.'
  const n = marcados.value.length
  if (!n) return 'Marque los supuestos que se cumplen o elija Ninguno.'
  const marcadosTexto = n === 1 ? '1 supuesto marcado' : `${n} supuestos marcados`
  return `${marcadosTexto}. Se preguntará si influyó en el precio.`
})

function alternar(valor) {
  ninguno.value = false
  marcados.value = marcados.value.includes(valor)
    ? marcados.value.filter((v) => v !== valor)
    : [...marcados.value, valor].sort((a, b) => a - b)
}

function alternarNinguno() {
  ninguno.value = !ninguno.value
  if (ninguno.value) marcados.value = []
}

function enviar() {
  if (listo.value) emit('responder', ninguno.value ? [] : [...marcados.value])
}
</script>

<template>
  <form class="supuestos" @submit.prevent="enviar">
    <fieldset class="supuestos__lista">
      <legend class="solo-lectores">Supuestos de vinculación del art. 68</legend>
      <label
        v-for="opcion in opciones"
        :key="opcion.valor"
        class="supuesto"
        :class="{ 'supuesto--marcado': marcados.includes(opcion.valor) }"
      >
        <input
          type="checkbox"
          class="supuesto__control"
          :checked="marcados.includes(opcion.valor)"
          @change="alternar(opcion.valor)"
        />
        <span class="supuesto__caja" aria-hidden="true" />
        <span class="supuesto__numero mono">{{ opcion.numero }}</span>
        <span class="supuesto__texto">{{ opcion.texto }}</span>
      </label>
      <label class="supuesto supuesto--ninguno" :class="{ 'supuesto--marcado': ninguno }">
        <input
          type="checkbox"
          class="supuesto__control"
          :checked="ninguno"
          @change="alternarNinguno"
        />
        <span class="supuesto__caja" aria-hidden="true" />
        <span class="supuesto__numero" />
        <span class="supuesto__texto">Ninguno</span>
      </label>
    </fieldset>

    <div class="supuestos__pie">
      <span class="supuestos__mensaje" role="status">{{ mensaje }}</span>
      <BaseButton type="submit" :disabled="!listo || ocupado">Continuar</BaseButton>
    </div>
  </form>
</template>

<style scoped>
.supuestos {
  display: grid;
  gap: 14px;
  max-width: 680px;
}

.supuestos__lista {
  margin: 0;
  padding: 0;
  border: 0;
  border-top: 1px solid var(--border-1);
}

.supuesto {
  position: relative;
  display: grid;
  grid-template-columns: 20px 36px minmax(0, 1fr);
  gap: 10px;
  align-items: start;
  margin: 0 -8px;
  padding: 11px 8px;
  border-bottom: 1px solid var(--border-1);
  cursor: pointer;
}

.supuesto:hover {
  background: var(--bg-page);
}

.supuesto--marcado,
.supuesto--marcado:hover {
  background: var(--bg-tint);
}

.supuesto__control {
  position: absolute;
  width: 1px;
  height: 1px;
  opacity: 0;
}

.supuesto__caja {
  position: relative;
  width: 20px;
  height: 20px;
  margin-top: 1px;
  border: 1.5px solid var(--seva-slate-400);
  border-radius: 5px;
  background: var(--bg-surface);
}

.supuesto--marcado .supuesto__caja {
  border-color: var(--seva-emerald-600);
  background: var(--seva-emerald-600);
}

/* Palomita dibujada con bordes (sin íconos fuera de menús). */
.supuesto--marcado .supuesto__caja::after {
  position: absolute;
  top: 2px;
  left: 5.5px;
  width: 5px;
  height: 10px;
  border: solid #fff;
  border-width: 0 2px 2px 0;
  transform: rotate(45deg);
  content: '';
}

.supuesto__control:focus-visible + .supuesto__caja {
  box-shadow: 0 0 0 3px rgb(5 150 105 / 0.3);
}

.supuesto__numero {
  color: var(--fg-3);
  font-size: 13px;
  line-height: 1.6;
}

.supuesto__texto {
  color: var(--fg-1);
  font-size: 15px;
  line-height: 1.5;
}

.supuesto--ninguno .supuesto__texto {
  font-weight: var(--weight-semibold);
}

.supuestos__pie {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
}

.supuestos__mensaje {
  color: var(--fg-2);
  font-size: 13px;
}
</style>
