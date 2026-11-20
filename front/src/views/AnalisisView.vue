<script setup>
import { computed, ref, watch } from 'vue'
import { RouterLink, useRoute, useRouter } from 'vue-router'

import { concluirAnalisis, obtenerAnalisis, responderAnalisis } from '@/api/analisis'
import { obtenerPreguntas } from '@/api/conocimiento'
import BaseButton from '@/components/BaseButton.vue'
import BaseDialog from '@/components/BaseDialog.vue'
import BaseAlert from '@/components/BaseAlert.vue'
import BasePill from '@/components/BasePill.vue'
import CalculoForm from '@/components/analisis/CalculoForm.vue'
import AyudaIncoterm from '@/components/analisis/AyudaIncoterm.vue'
import PasosAnalisis from '@/components/analisis/PasosAnalisis.vue'
import PreguntaActual from '@/components/analisis/PreguntaActual.vue'
import RecorridoAsistente from '@/components/analisis/RecorridoAsistente.vue'
import RevisionRespuestas from '@/components/analisis/RevisionRespuestas.vue'
import ResultadoAnalisis from '@/components/analisis/ResultadoAnalisis.vue'
import { useAvisosStore } from '@/stores/avisos'
import { useSesionStore } from '@/stores/sesion'
import { citaCorta } from '@/utils/etiquetas'
import { construirRecorrido, filasDeRevision, hechosDelRecorrido, rutaDe } from '@/utils/recorrido'

const route = useRoute()
const router = useRouter()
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
const descarteMetodo1 = computed(() =>
  resultado.value?.metodos_descartados.find((descarte) => descarte.metodo === 1),
)
// Asistente de aplicabilidad: una pregunta a la vez. "editando" es una respuesta que el
// usuario abrió para corregir; si no, se muestra la primera pregunta pendiente del motor.
const catalogo = ref({})
const editando = ref(null)
const respuestas = computed(() => analisis.value?.entrada.respuestas ?? {})
const enCalculo = computed(() => !editando.value && capa.value === 'C2')
const hechoActual = computed(
  () => editando.value ?? (enCalculo.value ? null : (preguntas.value[0]?.hecho ?? null)),
)
const preguntaActual = computed(() => {
  if (!hechoActual.value) return null
  return (
    preguntas.value.find((p) => p.hecho === hechoActual.value) ?? catalogo.value[hechoActual.value]
  )
})
const recorrido = computed(() =>
  construirRecorrido({
    respuestas: respuestas.value,
    pendientes: preguntas.value.map((p) => p.hecho),
    actual: hechoActual.value,
    descartes: resultado.value?.metodos_descartados ?? [],
  }),
)
const ubicacion = computed(() => recorrido.value.ubicacion)
const contestadas = computed(() => hechosDelRecorrido(respuestas.value))
const hayAnterior = computed(() =>
  editando.value ? contestadas.value.indexOf(editando.value) > 0 : contestadas.value.length > 0,
)
const inicioCascada = computed(
  () =>
    ubicacion.value?.grupo.id === 'CM' && ubicacion.value.posicion === 1 && descarteMetodo1.value,
)

// Al terminar la aplicabilidad (falta solo el cálculo o ya hay resultado) se muestran las
// respuestas registradas antes de seguir. "revisado" se vuelve a apagar con "Revisar respuestas".
const revisado = ref(false)
const filasRevision = computed(() =>
  filasDeRevision({
    respuestas: respuestas.value,
    catalogo: catalogo.value,
    descartes: resultado.value?.metodos_descartados ?? [],
  }),
)
const enRevision = computed(
  () =>
    !concluido.value &&
    !editando.value &&
    !revisado.value &&
    (enCalculo.value || completo.value) &&
    filasRevision.value.length > 0,
)
const pasoActual = computed(() => {
  if (enRevision.value) return 'C1'
  return completo.value ? 'resultado' : capa.value
})

const folio = computed(() => analisis.value?.folio ?? `Análisis ${analisis.value?.id}`)
const esPropio = computed(() => analisis.value?.usuario_id === sesion.usuario?.id)

async function cargar(id) {
  cargando.value = true
  revisado.value = false
  editando.value = null
  error.value = ''
  try {
    analisis.value = await obtenerAnalisis(id)
  } catch (e) {
    error.value = e.message
  } finally {
    cargando.value = false
  }
}

async function responder(nuevas) {
  error.value = ''
  enviando.value = true
  try {
    analisis.value = await responderAnalisis(analisis.value.id, nuevas)
    editando.value = null
  } catch (e) {
    error.value = e.message
  } finally {
    enviando.value = false
  }
}

function responderActual(valor) {
  const hecho = hechoActual.value
  // Al corregir con la misma respuesta no hay nada que enviar: se sigue adelante.
  if (editando.value && JSON.stringify(respuestas.value[hecho]) === JSON.stringify(valor)) {
    editando.value = null
    return
  }
  responder({ [hecho]: valor })
}

function anterior() {
  const lista = contestadas.value
  const indice = editando.value ? lista.indexOf(editando.value) : lista.length
  if (indice > 0) editando.value = lista[indice - 1]
}

async function guardarBorrador() {
  avisos.mostrar(`Borrador ${folio.value} guardado`)
  await router.push({ name: 'historial' })
}

obtenerPreguntas()
  .then((lista) => (catalogo.value = Object.fromEntries(lista.map((p) => [p.hecho, p]))))
  .catch(() => {})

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
          <BaseButton v-if="!completo" variante="fantasma" tamano="sm" @click="guardarBorrador">
            Guardar borrador
          </BaseButton>
        </div>
        <PasosAnalisis :actual="pasoActual" />
      </template>

      <BaseAlert v-if="error" tono="error" :titulo="error" class="vista__error" />

      <template v-if="completo && !enRevision">
        <ResultadoAnalisis :resultado="resultado" :entrada="analisis.entrada" />
        <div v-if="!concluido" class="vista__acciones">
          <BaseButton v-if="filasRevision.length" variante="secundario" @click="revisado = false">
            Revisar respuestas
          </BaseButton>
          <BaseButton v-if="esPropio" @click="confirmandoGuardar = true">
            Guardar valoración
          </BaseButton>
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

      <div v-else class="asistente">
        <div class="asistente__principal">
          <BaseAlert v-if="inicioCascada" tono="info" titulo="El valor de transacción no aplica">
            {{ descarteMetodo1.motivo }} ({{ citaCorta(descarteMetodo1.fundamento) }}). Se evalúan
            los métodos 2 a 6 en orden.
          </BaseAlert>
          <PreguntaActual
            v-if="preguntaActual"
            :pregunta="preguntaActual"
            :valor="respuestas[preguntaActual.hecho] ?? null"
            :ruta="ubicacion ? rutaDe(ubicacion.elemento, ubicacion.grupo) : ''"
            :conteo="
              ubicacion
                ? `Pregunta ${ubicacion.posicion} de ${ubicacion.grupo.elementos.length}`
                : ''
            "
            :ocupado="enviando"
            :hay-anterior="hayAnterior"
            @responder="responderActual"
            @anterior="anterior"
          />
          <RevisionRespuestas
            v-else-if="enRevision"
            :filas="filasRevision"
            :metodo="resultado.metodo_sugerido"
            :accion="completo ? 'Ver resultado' : 'Continuar con el cálculo'"
            :ocupado="enviando"
            @cambiar="(hecho) => (editando = hecho)"
            @continuar="revisado = true"
          />
          <template v-else-if="enCalculo">
            <p class="asistente__ruta">Cálculo del valor en aduana</p>
            <AyudaIncoterm :incoterm="analisis.entrada.factura.incoterm" />
            <CalculoForm
              :preguntas="preguntas"
              :moneda="analisis.entrada.factura.moneda"
              :enviando="enviando"
              @enviar="responder"
            />
          </template>
        </div>
        <RecorridoAsistente :grupos="recorrido.grupos" @corregir="(hecho) => (editando = hecho)" />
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
  gap: var(--space-3);
  justify-content: flex-end;
  margin-top: var(--space-8);
}

.asistente {
  display: grid;
  grid-template-columns: minmax(0, 1fr) 300px;
  gap: 56px;
  align-items: start;
}

.asistente__principal {
  display: grid;
  gap: 22px;
  min-width: 0;
}

.asistente__ruta {
  color: var(--fg-2);
  font: var(--weight-medium) 13px var(--font-body);
}

@media (max-width: 1100px) {
  .asistente {
    grid-template-columns: 1fr;
  }
}
</style>
