<script setup>
import { computed, markRaw, nextTick, onBeforeUnmount, onMounted, ref, watch } from 'vue'

import BaseAlert from '@/components/BaseAlert.vue'
import { RUTA_LEY, cargarPdf } from '@/utils/pdf'

// Visor de la Ley Aduanera (prototipo, "Marco legal"): página, zoom y descarga.
const ZOOM_MIN = 0.6
const ZOOM_MAX = 2.5
const PASO_ZOOM = 0.15

const documento = ref(null)
const estado = ref('cargando') // cargando | listo | error
const error = ref('')
const pagina = ref(1)
const zoom = ref(1)
const lienzo = ref(null)
const visor = ref(null)
let tarea = null
let observador = null

const total = computed(() => documento.value?.numPages ?? 0)
const porcentaje = computed(() => `${Math.round(zoom.value * 100)} %`)

function irA(numero) {
  if (!total.value) return
  pagina.value = Math.min(Math.max(1, Math.trunc(numero) || 1), total.value)
}

function acercar() {
  zoom.value = Math.min(ZOOM_MAX, +(zoom.value + PASO_ZOOM).toFixed(2))
}

function alejar() {
  zoom.value = Math.max(ZOOM_MIN, +(zoom.value - PASO_ZOOM).toFixed(2))
}

async function dibujar() {
  if (!documento.value || !lienzo.value || !visor.value) return
  const hoja = await documento.value.getPage(pagina.value)
  const base = hoja.getViewport({ scale: 1 })
  const ancho = Math.min(visor.value.clientWidth, 1000) - 48
  const escala = (ancho / base.width) * zoom.value
  const densidad = window.devicePixelRatio || 1
  const vista = hoja.getViewport({ scale: escala * densidad })
  const canvas = lienzo.value
  canvas.width = vista.width
  canvas.height = vista.height
  canvas.style.width = `${vista.width / densidad}px`
  canvas.style.height = `${vista.height / densidad}px`
  tarea?.cancel()
  tarea = hoja.render({ canvasContext: canvas.getContext('2d'), viewport: vista })
  await tarea.promise.catch(() => {})
}

watch([pagina, zoom], dibujar)

onMounted(async () => {
  try {
    documento.value = markRaw(await cargarPdf(RUTA_LEY))
    estado.value = 'listo'
    await nextTick()
    await dibujar()
    if (window.ResizeObserver && visor.value) {
      observador = new ResizeObserver(() => dibujar())
      observador.observe(visor.value)
    }
  } catch (e) {
    estado.value = 'error'
    error.value = e?.message ?? String(e)
  }
})

onBeforeUnmount(() => {
  observador?.disconnect()
  tarea?.cancel()
})
</script>

<template>
  <section>
    <div class="pagina__encabezado">
      <div class="pagina__titulo">
        <h1>Marco legal</h1>
        <p class="pagina__contexto">Artículos de la Ley Aduanera aplicables a la valoración.</p>
      </div>
      <a :href="RUTA_LEY" download="ley-aduanera.pdf" class="descargar">Descargar PDF</a>
    </div>

    <div class="ley">
      <div class="ley__barra" role="toolbar" aria-label="Controles del visor">
        <div class="ley__grupo">
          <button
            type="button"
            class="control control--texto"
            :disabled="pagina <= 1"
            @click="irA(pagina - 1)"
          >
            Anterior
          </button>
          <label class="ley__pagina">
            <span class="solo-lectores">Página</span>
            <input
              :value="pagina"
              class="mono"
              inputmode="numeric"
              @change="irA(Number($event.target.value))"
            />
          </label>
          <span class="ley__total"
            >de <span class="mono">{{ total || '–' }}</span></span
          >
          <button
            type="button"
            class="control control--texto"
            :disabled="!total || pagina >= total"
            @click="irA(pagina + 1)"
          >
            Siguiente
          </button>
        </div>
        <div class="ley__grupo">
          <button type="button" class="control" aria-label="Alejar" @click="alejar">−</button>
          <span class="mono ley__zoom">{{ porcentaje }}</span>
          <button type="button" class="control" aria-label="Acercar" @click="acercar">+</button>
          <button type="button" class="control control--texto" @click="zoom = 1">Ajustar</button>
        </div>
      </div>

      <div ref="visor" class="ley__visor" :class="{ 'ley__visor--ampliado': zoom > 1 }">
        <p v-if="estado === 'cargando'" class="ley__mensaje" role="status">
          Cargando la Ley Aduanera…
        </p>
        <BaseAlert
          v-else-if="estado === 'error'"
          tono="error"
          :titulo="`No se pudo cargar el PDF. ${error}`"
        />
        <canvas v-show="estado === 'listo'" ref="lienzo" class="ley__hoja" />
      </div>
    </div>
  </section>
</template>

<style scoped>
.descargar {
  display: inline-flex;
  align-items: center;
  height: 42px;
  padding: 0 18px;
  border: 1px solid var(--seva-emerald-600);
  border-radius: var(--radius-sm);
  color: var(--seva-emerald-700);
  font: var(--weight-semibold) 14px var(--font-body);
  text-decoration: none;
  white-space: nowrap;
}

.descargar:hover {
  background: var(--seva-mint-50);
}

.ley {
  overflow: hidden;
  border: 1px solid var(--border-1);
  border-radius: var(--radius-lg);
  background: var(--bg-surface);
}

.ley__barra {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: var(--space-3);
  padding: 10px 14px;
  border-bottom: 1px solid var(--border-1);
}

.ley__grupo {
  display: flex;
  align-items: center;
  gap: var(--space-2);
}

.control {
  display: grid;
  place-items: center;
  width: 36px;
  height: 36px;
  border: 1px solid var(--border-1);
  border-radius: var(--radius-sm);
  background: var(--bg-surface);
  color: var(--fg-1);
  font: var(--weight-medium) 16px var(--font-body);
  cursor: pointer;
}

.control--texto {
  width: auto;
  padding: 0 12px;
  font: var(--weight-medium) 14px var(--font-body);
}

.control:disabled {
  color: var(--seva-slate-400);
  cursor: not-allowed;
}

.ley__pagina input {
  width: 56px;
  height: 36px;
  border: 1px solid var(--border-2);
  border-radius: var(--radius-sm);
  font-size: 14px;
  text-align: center;
}

.ley__total,
.ley__zoom {
  color: var(--fg-2);
  font-size: 13px;
}

.ley__zoom {
  min-width: 52px;
  text-align: center;
}

.ley__visor {
  display: grid;
  justify-items: center;
  min-height: 480px;
  max-height: calc(100vh - 260px);
  padding: 24px;
  overflow: auto;
  background: var(--seva-gray-50);
}

.ley__visor--ampliado {
  justify-items: start;
}

.ley__hoja {
  box-shadow: 0 1px 2px rgb(15 23 42 / 0.08);
}

.ley__mensaje {
  align-self: center;
  color: var(--fg-2);
}
</style>
