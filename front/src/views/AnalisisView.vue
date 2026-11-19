<script setup>
import { computed, ref, watch } from 'vue'
import { useRoute } from 'vue-router'

import { concluirAnalisis, obtenerAnalisis, responderAnalisis } from '@/api/analisis'
import BaseButton from '@/components/BaseButton.vue'
import BaseCard from '@/components/BaseCard.vue'
import BaseDialog from '@/components/BaseDialog.vue'
import EyebrowLabel from '@/components/EyebrowLabel.vue'
import AyudaIncoterm from '@/components/analisis/AyudaIncoterm.vue'
import PasosAnalisis from '@/components/analisis/PasosAnalisis.vue'
import PreguntasForm from '@/components/analisis/PreguntasForm.vue'
import ResultadoAnalisis from '@/components/analisis/ResultadoAnalisis.vue'
import { useAvisosStore } from '@/stores/avisos'
import { useMigasStore } from '@/stores/migas'
import { CAPAS } from '@/utils/etiquetas'

const TITULOS = {
  C1: '¿Se puede usar el precio de la factura?',
  CM: 'Métodos secundarios de valoración',
  C2: 'Cálculo del valor en aduana',
  resultado: 'Resultado del análisis',
}

const route = useRoute()
const migas = useMigasStore()
const avisos = useAvisosStore()
const confirmandoGuardar = ref(false)
const guardando = ref(false)
const analisis = ref(null)
const cargando = ref(true)
const enviando = ref(false)
const error = ref('')

const resultado = computed(() => analisis.value?.resultado)
// El motor ya no tiene preguntas (hay resultado) · el usuario la guardó (es inmutable).
const completo = computed(() => resultado.value?.estado === 'completo')
const concluido = computed(() => analisis.value?.estado === 'completo')
const preguntas = computed(() => resultado.value?.preguntas_pendientes ?? [])
const capa = computed(() => preguntas.value[0]?.capa ?? 'C1')
const pasoActual = computed(() => (completo.value ? 'resultado' : capa.value))
const descarteMetodo1 = computed(() =>
  resultado.value?.metodos_descartados.find((descarte) => descarte.metodo === 1),
)
const cascada = computed(() => {
  if (descarteMetodo1.value) return true
  if (resultado.value?.metodo_sugerido === 1) return false
  return null
})

async function cargar(id) {
  cargando.value = true
  error.value = ''
  try {
    analisis.value = await obtenerAnalisis(id)
    migas.fijar(analisis.value.folio ?? `Análisis ${analisis.value.id}`, { mono: true })
  } catch (e) {
    error.value = e.message
  } finally {
    cargando.value = false
  }
}

async function responder(respuestas) {
  error.value = ''
  enviando.value = true
  try {
    analisis.value = await responderAnalisis(analisis.value.id, respuestas)
    window.scrollTo?.({ top: 0, behavior: 'smooth' })
  } catch (e) {
    error.value = e.message
  } finally {
    enviando.value = false
  }
}

async function guardar() {
  error.value = ''
  guardando.value = true
  try {
    analisis.value = await concluirAnalisis(analisis.value.id)
    confirmandoGuardar.value = false
    avisos.mostrar(`Valoración ${analisis.value.folio ?? analisis.value.id} guardada`)
  } catch (e) {
    confirmandoGuardar.value = false
    error.value = e.message
  } finally {
    guardando.value = false
  }
}

watch(() => route.params.id, cargar, { immediate: true })
</script>

<template>
  <section class="vista">
    <p v-if="cargando" class="vista__estado">Cargando análisis…</p>

    <template v-else-if="analisis">
      <header class="vista__encabezado">
        <EyebrowLabel>
          {{ analisis.folio ?? `Análisis #${analisis.id}` }} ·
          {{ concluido ? 'Concluida' : 'Borrador' }}
        </EyebrowLabel>
        <h1>{{ TITULOS[pasoActual] }}</h1>
        <PasosAnalisis :actual="pasoActual" :cascada="cascada" />
      </header>

      <p v-if="error" class="vista__error" role="alert">{{ error }}</p>

      <template v-if="completo">
        <ResultadoAnalisis :resultado="resultado" :entrada="analisis.entrada" />
        <div v-if="!concluido" class="vista__acciones">
          <BaseButton @click="confirmandoGuardar = true">Guardar valoración</BaseButton>
        </div>
        <BaseDialog
          :abierto="confirmandoGuardar"
          titulo="Guardar valoración"
          :texto="`La valoración ${analisis.folio ?? ''} se guardará como concluida y ya no podrá modificarse.`"
          accion="Guardar valoración"
          :ocupado="guardando"
          @confirmar="guardar"
          @cancelar="confirmandoGuardar = false"
        />
      </template>

      <template v-else>
        <p v-if="capa === 'CM' && descarteMetodo1" class="vista__aviso">
          <strong>Se descartó el valor de transacción.</strong> {{ descarteMetodo1.motivo }} ({{
            descarteMetodo1.fundamento
          }}). Se evalúan los métodos secundarios en orden.
        </p>
        <AyudaIncoterm v-if="capa === 'C2'" :incoterm="analisis.entrada.factura.incoterm" />
        <BaseCard :eyebrow="CAPAS[capa]" titulo="Responde para continuar">
          <PreguntasForm
            :preguntas="preguntas"
            :enviando="enviando"
            :texto-enviar="capa === 'C2' ? 'Calcular valor en aduana' : 'Continuar'"
            @enviar="responder"
          />
        </BaseCard>
      </template>
    </template>

    <p v-else class="vista__error" role="alert">{{ error }}</p>
  </section>
</template>

<style scoped>
.vista {
  display: flex;
  flex-direction: column;
  gap: var(--espacio-6);
  max-width: 1040px;
}

.vista__encabezado {
  display: flex;
  flex-direction: column;
  gap: var(--espacio-3);
}

.vista__acciones {
  display: flex;
  justify-content: flex-end;
}

.vista__estado {
  color: var(--color-texto-suave);
}

.vista__aviso {
  padding: var(--espacio-3) var(--espacio-4);
  border-left: 3px solid var(--color-esmeralda);
  border-radius: var(--radio-control);
  background: var(--color-superficie);
  font-size: 0.875rem;
}

.vista__error {
  padding: var(--espacio-2) var(--espacio-3);
  border-radius: var(--radio-control);
  background: #fef2f2;
  color: var(--color-error);
  font-size: 0.875rem;
}
</style>
