<script setup>
import { computed, ref, watch } from 'vue'
import { RouterLink, useRoute } from 'vue-router'

import { concluirAnalisis, obtenerAnalisis, responderAnalisis } from '@/api/analisis'
import BaseButton from '@/components/BaseButton.vue'
import BaseCard from '@/components/BaseCard.vue'
import BaseDialog from '@/components/BaseDialog.vue'
import BaseAlert from '@/components/BaseAlert.vue'
import BasePill from '@/components/BasePill.vue'
import AyudaIncoterm from '@/components/analisis/AyudaIncoterm.vue'
import PasosAnalisis from '@/components/analisis/PasosAnalisis.vue'
import PreguntasForm from '@/components/analisis/PreguntasForm.vue'
import ResultadoAnalisis from '@/components/analisis/ResultadoAnalisis.vue'
import { useAvisosStore } from '@/stores/avisos'
import { useSesionStore } from '@/stores/sesion'
import { citaCorta } from '@/utils/etiquetas'

// Fase de la pregunta, como la ruta del prototipo ("Método 1, Valor de transacción").
const FASES = {
  C1: 'Método 1, Valor de transacción',
  CM: 'Métodos 2 a 6',
  C2: 'Cálculo del valor en aduana',
}

const route = useRoute()
const sesion = useSesionStore()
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
const folio = computed(() => analisis.value?.folio ?? `Análisis ${analisis.value?.id}`)
const esPropio = computed(() => analisis.value?.usuario_id === sesion.usuario?.id)

async function cargar(id) {
  cargando.value = true
  error.value = ''
  try {
    analisis.value = await obtenerAnalisis(id)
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
  <section>
    <p v-if="cargando" class="vista__estado">Cargando…</p>

    <template v-else-if="analisis">
      <template v-if="concluido">
        <nav class="volver" aria-label="Ruta">
          <RouterLink :to="{ name: 'historial' }">Historial</RouterLink>
          <span aria-hidden="true">/</span>
          <span class="mono" aria-current="page">{{ folio }}</span>
          <BasePill variante="exito">Concluida</BasePill>
        </nav>
      </template>
      <template v-else>
        <div class="pagina__encabezado">
          <div class="pagina__titulo">
            <h1>Nueva valoración</h1>
            <p class="pagina__contexto">
              Folio <span class="mono vista__folio">{{ folio }}</span>
            </p>
          </div>
        </div>
        <PasosAnalisis :actual="pasoActual" />
      </template>

      <BaseAlert v-if="error" tono="error" :titulo="error" class="vista__error" />

      <template v-if="completo">
        <ResultadoAnalisis :resultado="resultado" :entrada="analisis.entrada" />
        <div v-if="!concluido && esPropio" class="vista__acciones">
          <BaseButton @click="confirmandoGuardar = true">Guardar valoración</BaseButton>
        </div>
        <BaseDialog
          :abierto="confirmandoGuardar"
          titulo="Guardar valoración"
          :texto="`La valoración ${folio} se guardará como concluida y ya no podrá modificarse.`"
          accion="Guardar valoración"
          :ocupado="guardando"
          @confirmar="guardar"
          @cancelar="confirmandoGuardar = false"
        />
      </template>

      <div v-else class="preguntas-vista">
        <p class="preguntas-vista__fase">{{ FASES[capa] }}</p>
        <BaseAlert
          v-if="capa === 'CM' && descarteMetodo1"
          tono="info"
          titulo="El valor de transacción no aplica"
        >
          {{ descarteMetodo1.motivo }} ({{ citaCorta(descarteMetodo1.fundamento) }}). Se evalúan los
          métodos 2 a 6 en orden.
        </BaseAlert>
        <AyudaIncoterm v-if="capa === 'C2'" :incoterm="analisis.entrada.factura.incoterm" />
        <BaseCard>
          <PreguntasForm
            :preguntas="preguntas"
            :enviando="enviando"
            :texto-enviar="capa === 'C2' ? 'Calcular valor en aduana' : 'Continuar'"
            @enviar="responder"
          />
        </BaseCard>
      </div>
    </template>

    <BaseAlert v-else tono="error" :titulo="error" />
  </section>
</template>

<style scoped>
.vista__estado {
  color: var(--fg-2);
}

.vista__folio {
  color: var(--fg-1);
}

.vista__error {
  margin-bottom: var(--space-6);
}

.volver {
  display: flex;
  gap: var(--space-2);
  align-items: center;
  margin-bottom: 28px;
  color: var(--fg-3);
  font-size: 14px;
}

.volver a {
  color: var(--fg-2);
  text-decoration: none;
}

.volver a:hover {
  color: var(--seva-emerald-700);
}

.volver .mono {
  color: var(--fg-1);
}

.vista__acciones {
  display: flex;
  justify-content: flex-end;
  margin-top: var(--space-8);
}

.preguntas-vista {
  display: grid;
  gap: var(--space-5);
  max-width: 880px;
}

.preguntas-vista__fase {
  color: var(--fg-2);
  font: var(--weight-medium) 13px var(--font-body);
}
</style>
