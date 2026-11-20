<script setup>
import { computed, ref, watch } from 'vue'

import BaseButton from '@/components/BaseButton.vue'
import { normalizarMonto } from '@/utils/montos'
import ExplicacionPregunta from './ExplicacionPregunta.vue'

// Capa 2 (fase "Cálculo" del paso 2): montos que se suman o se restan al precio, en la moneda
// de la factura. Un monto vacío cuenta como 0. El orden y las preguntas los decide el motor;
// aquí solo se agrupan por el artículo de su ayuda.
const props = defineProps({
  preguntas: { type: Array, required: true },
  moneda: { type: String, default: '' },
  enviando: { type: Boolean, default: false },
})
const emit = defineEmits(['enviar'])

const valores = ref({})
const errores = ref({})
const explicada = ref(null)

watch(
  () => props.preguntas,
  (preguntas) => {
    valores.value = Object.fromEntries(
      preguntas.map((p) => [p.hecho, p.tipo === 'bool' ? null : '']),
    )
    errores.value = {}
  },
  { immediate: true },
)

const cita = (pregunta) => pregunta.ayuda?.articulo ?? ''

const grupos = computed(() => {
  const definidos = [
    { id: 'suman', titulo: 'Incrementables', cita: 'Art. 65 LA', preguntas: [] },
    { id: 'restan', titulo: 'No integrables', cita: 'Art. 66 LA', preguntas: [] },
    { id: 'otros', titulo: 'Otros datos', cita: '', preguntas: [] },
  ]
  for (const pregunta of props.preguntas) {
    const articulo = cita(pregunta)
    const grupo = /Art\. 6[45]\b/.test(articulo)
      ? definidos[0]
      : /Art\. 66\b/.test(articulo)
        ? definidos[1]
        : definidos[2]
    grupo.preguntas.push(pregunta)
  }
  return definidos.filter((grupo) => grupo.preguntas.length)
})

function validar() {
  const e = {}
  for (const pregunta of props.preguntas) {
    const valor = valores.value[pregunta.hecho]
    if (pregunta.tipo === 'bool' && valor === null) e[pregunta.hecho] = 'Elija sí o no.'
    if (pregunta.tipo === 'decimal' && valor.trim() && normalizarMonto(valor) === null) {
      e[pregunta.hecho] = 'Escriba un monto, por ejemplo 150.00.'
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
    respuestas[pregunta.hecho] =
      pregunta.tipo === 'decimal' ? (valor.trim() ? normalizarMonto(valor) : '0') : valor
  }
  emit('enviar', respuestas)
}

function limpiar(hecho, evento) {
  valores.value[hecho] = evento.target.value.replace(/[^0-9.,]/g, '')
  evento.target.value = valores.value[hecho]
}
</script>

<template>
  <form class="calculo" novalidate @submit.prevent="enviar">
    <section v-for="grupo in grupos" :key="grupo.id" class="grupo" :aria-label="grupo.titulo">
      <div class="grupo__encabezado">
        <h3 class="grupo__titulo">{{ grupo.titulo }}</h3>
        <span v-if="grupo.cita" class="mono grupo__cita">{{ grupo.cita }}</span>
      </div>

      <div
        v-for="pregunta in grupo.preguntas"
        :key="pregunta.hecho"
        class="concepto"
        :class="{ 'concepto--error': errores[pregunta.hecho] }"
      >
        <div class="concepto__texto">
          <label :for="`calculo-${pregunta.hecho}`" class="concepto__pregunta">
            {{ pregunta.texto }}
          </label>
          <span class="concepto__apoyo">
            <span class="mono">{{ cita(pregunta) }}</span>
            <button
              v-if="pregunta.ayuda"
              type="button"
              class="concepto__explicar"
              @click="explicada = pregunta"
            >
              ¿Qué significa esto?
            </button>
          </span>
          <span v-if="errores[pregunta.hecho]" class="concepto__error" role="alert">
            {{ errores[pregunta.hecho] }}
          </span>
        </div>

        <div v-if="pregunta.tipo === 'bool'" class="concepto__si-no">
          <button
            v-for="opcion in [
              { valor: true, texto: 'Sí' },
              { valor: false, texto: 'No' },
            ]"
            :id="opcion.valor ? `calculo-${pregunta.hecho}` : undefined"
            :key="opcion.texto"
            type="button"
            class="opcion"
            :class="{ 'opcion--elegida': valores[pregunta.hecho] === opcion.valor }"
            :aria-pressed="valores[pregunta.hecho] === opcion.valor"
            @click="valores[pregunta.hecho] = opcion.valor"
          >
            {{ opcion.texto }}
          </button>
        </div>
        <div v-else class="monto">
          <input
            :id="`calculo-${pregunta.hecho}`"
            :value="valores[pregunta.hecho]"
            class="mono monto__campo"
            inputmode="decimal"
            placeholder="0.00"
            :aria-invalid="!!errores[pregunta.hecho] || undefined"
            @input="limpiar(pregunta.hecho, $event)"
          />
          <span class="mono monto__moneda">{{ moneda }}</span>
        </div>
      </div>
    </section>

    <div class="calculo__acciones">
      <BaseButton type="submit" :disabled="enviando">
        {{ enviando ? 'Calculando…' : 'Calcular valor en aduana' }}
      </BaseButton>
    </div>

    <ExplicacionPregunta
      v-if="explicada"
      :pregunta="explicada"
      :abierto="!!explicada"
      @cerrar="explicada = null"
    />
  </form>
</template>

<style scoped>
.calculo {
  display: grid;
  gap: 32px;
}

.grupo {
  display: grid;
}

.grupo__encabezado {
  display: flex;
  align-items: baseline;
  gap: 12px;
  padding-bottom: 10px;
  border-bottom: 1px solid var(--border-1);
}

.grupo__titulo {
  font-size: 18px;
}

.grupo__cita {
  color: var(--fg-2);
  font-size: 12px;
}

.concepto {
  display: grid;
  grid-template-columns: minmax(0, 1fr) 220px;
  gap: 24px;
  align-items: center;
  padding: 14px 0;
  border-bottom: 1px solid var(--border-1);
}

.concepto__texto {
  display: grid;
  gap: 4px;
}

.concepto__pregunta {
  color: var(--fg-1);
  font-size: 15px;
  line-height: 1.45;
}

.concepto__apoyo {
  display: flex;
  flex-wrap: wrap;
  align-items: baseline;
  gap: 14px;
  color: var(--fg-2);
  font-size: 12px;
}

.concepto__explicar {
  padding: 0;
  border: 0;
  background: transparent;
  color: var(--seva-emerald-700);
  font: var(--weight-medium) 13px var(--font-body);
  text-decoration: underline;
  text-underline-offset: 3px;
  cursor: pointer;
}

.concepto__error {
  color: var(--seva-error-icon);
  font-size: 13px;
}

.monto {
  display: flex;
  align-items: center;
  height: 40px;
  border: 1px solid var(--border-2);
  border-radius: var(--radius-sm);
  background: var(--bg-surface);
}

.monto:focus-within {
  border-color: var(--seva-emerald-600);
  box-shadow: 0 0 0 3px rgb(5 150 105 / 0.2);
}

.concepto--error .monto {
  border-color: var(--seva-error-icon);
}

.monto__campo {
  flex: 1;
  min-width: 0;
  height: 100%;
  padding: 0 10px;
  border: 0;
  background: transparent;
  color: var(--fg-1);
  font-size: 14px;
  text-align: right;
  outline: none;
}

.monto__moneda {
  padding: 0 12px 0 4px;
  color: var(--fg-2);
  font-size: 13px;
}

.concepto__si-no {
  display: flex;
  gap: 8px;
}

.opcion {
  flex: 1;
  height: 40px;
  border: 1px solid var(--border-2);
  border-radius: var(--radius-sm);
  background: var(--bg-surface);
  color: var(--fg-1);
  font: var(--weight-semibold) 14px var(--font-body);
  cursor: pointer;
}

.opcion--elegida {
  border: 2px solid var(--seva-emerald-600);
  background: var(--bg-tint);
  color: var(--seva-forest-900);
}

.calculo__acciones {
  display: flex;
  justify-content: flex-end;
}

@media (max-width: 760px) {
  .concepto {
    grid-template-columns: 1fr;
    gap: 10px;
  }
}
</style>
