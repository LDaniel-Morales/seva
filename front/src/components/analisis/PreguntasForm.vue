<script setup>
import { ref, watch } from 'vue'

import BaseButton from '@/components/BaseButton.vue'
import BaseInput from '@/components/BaseInput.vue'
import BaseOptions from '@/components/BaseOptions.vue'
import BaseSelect from '@/components/BaseSelect.vue'
import { opcionesDe } from '@/utils/etiquetas'
import { normalizarMonto } from '@/utils/montos'

// Pinta las preguntas pendientes que devuelve el motor según el tipo de cada hecho.
const props = defineProps({
  preguntas: { type: Array, required: true },
  enviando: { type: Boolean, default: false },
  textoEnviar: { type: String, default: 'Continuar' },
})
const emit = defineEmits(['enviar'])

const SI_NO = [
  { valor: true, texto: 'Sí' },
  { valor: false, texto: 'No' },
]
// bool empieza en null (sin contestar); "?? ''" lo confundiría con un valor vacío.
const VALOR_INICIAL = { bool: null, lista: [], enum: '', decimal: '', fecha: '' }

const valores = ref({})
const errores = ref({})

watch(
  () => props.preguntas,
  (preguntas) => {
    valores.value = Object.fromEntries(
      preguntas.map((p) => [p.hecho, structuredClone(VALOR_INICIAL[p.tipo])]),
    )
    errores.value = {}
  },
  { immediate: true },
)

function ayuda(pregunta) {
  const fundamento = `Fundamento: ${pregunta.fundamento}`
  return pregunta.tipo === 'lista'
    ? `Deja todo sin marcar si no se cumple ninguno. ${fundamento}`
    : fundamento
}

function validar() {
  const e = {}
  for (const pregunta of props.preguntas) {
    const valor = valores.value[pregunta.hecho]
    if (pregunta.tipo === 'bool' && valor === null) e[pregunta.hecho] = 'Elige sí o no.'
    if (pregunta.tipo === 'enum' && valor === '') e[pregunta.hecho] = 'Elige una opción.'
    if (pregunta.tipo === 'fecha' && !valor) e[pregunta.hecho] = 'Indica la fecha.'
    if (pregunta.tipo === 'decimal' && normalizarMonto(valor) === null) {
      e[pregunta.hecho] = 'Escribe un monto, por ejemplo 150.00; 0 si no aplica.'
    }
  }
  errores.value = e
  return Object.keys(e).length === 0
}

function enviar() {
  if (!validar()) return
  const respuestas = {}
  for (const pregunta of props.preguntas) {
    const valor = valores.value[pregunta.hecho]
    respuestas[pregunta.hecho] = pregunta.tipo === 'decimal' ? normalizarMonto(valor) : valor
  }
  emit('enviar', respuestas)
}
</script>

<template>
  <form class="preguntas" novalidate @submit.prevent="enviar">
    <template v-for="pregunta in preguntas" :key="pregunta.hecho">
      <BaseOptions
        class="preguntas__ancha"
        v-if="pregunta.tipo === 'bool'"
        v-model="valores[pregunta.hecho]"
        :etiqueta="pregunta.texto"
        :opciones="SI_NO"
        en-linea
        :ayuda="ayuda(pregunta)"
        :error="errores[pregunta.hecho]"
      />
      <BaseOptions
        class="preguntas__ancha"
        v-else-if="pregunta.tipo === 'lista' && pregunta.dominio"
        v-model="valores[pregunta.hecho]"
        tipo="checkbox"
        :etiqueta="pregunta.texto"
        :opciones="opcionesDe(pregunta.hecho, pregunta.dominio)"
        :ayuda="ayuda(pregunta)"
      />
      <BaseOptions
        class="preguntas__ancha"
        v-else-if="pregunta.tipo === 'enum' && pregunta.dominio.length <= 4"
        v-model="valores[pregunta.hecho]"
        :etiqueta="pregunta.texto"
        :opciones="opcionesDe(pregunta.hecho, pregunta.dominio)"
        :ayuda="ayuda(pregunta)"
        :error="errores[pregunta.hecho]"
      />
      <BaseSelect
        v-else-if="pregunta.tipo === 'enum'"
        v-model="valores[pregunta.hecho]"
        :etiqueta="pregunta.texto"
        :opciones="opcionesDe(pregunta.hecho, pregunta.dominio)"
        :ayuda="ayuda(pregunta)"
        :error="errores[pregunta.hecho]"
      />
      <BaseInput
        v-else
        v-model="valores[pregunta.hecho]"
        :etiqueta="pregunta.texto"
        :type="pregunta.tipo === 'fecha' ? 'date' : 'text'"
        :inputmode="pregunta.tipo === 'decimal' ? 'decimal' : undefined"
        :placeholder="pregunta.tipo === 'decimal' ? '0.00' : undefined"
        :ayuda="ayuda(pregunta)"
        :error="errores[pregunta.hecho]"
      />
    </template>
    <div class="preguntas__acciones">
      <BaseButton type="submit" :disabled="enviando">
        {{ enviando ? 'Analizando…' : textoEnviar }}
      </BaseButton>
    </div>
  </form>
</template>

<style scoped>
/* Los montos se acomodan en columnas; las preguntas con opciones ocupan todo el ancho. */
.preguntas {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));
  align-items: start;
  gap: var(--espacio-6) var(--espacio-4);
}

.preguntas__ancha,
.preguntas__acciones {
  grid-column: 1 / -1;
}

.preguntas__acciones {
  display: flex;
  justify-content: flex-end;
}
</style>
