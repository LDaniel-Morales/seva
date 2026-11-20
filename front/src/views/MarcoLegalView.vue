<script setup>
import { computed, markRaw, nextTick, onBeforeUnmount, onMounted, ref, watch } from 'vue'

import SevaIcon from '@/components/SevaIcon.vue'
import {
  ARTICULOS_CLAVE,
  articuloEnCurso,
  buscarEnLey,
  indexarArticulos,
  sinAcentos,
} from '@/utils/ley'
import { RUTA_LEY, cargarPdf, extraerTextos } from '@/utils/pdf'

// Visor de la Ley Aduanera con búsqueda y artículos clave (prototipo v2, "Marco legal").
const props = defineProps({
  // Artículo que se abre al entrar (/marco-legal?art=64).
  articulo: { type: Number, default: null },
})

const ZOOM_MIN = 0.6
const ZOOM_MAX = 2.5
const PASO_ZOOM = 0.15

const documento = ref(null)
const estado = ref('cargando') // cargando | listo | error
const error = ref('')
const pagina = ref(1)
const zoom = ref(1)
const textos = ref([])
const indice = ref({})
const consulta = ref('')
const resultados = ref(null)
const lienzo = ref(null)
const visor = ref(null)
let tarea = null
let observador = null

const total = computed(() => documento.value?.numPages ?? 0)
const porcentaje = computed(() => `${Math.round(zoom.value * 100)}%`)
// Artículo elegido por enlace, búsqueda o lista; manda mientras se siga en su página
// (en una misma página pueden empezar varios artículos).
const elegido = ref(null)
const enCurso = computed(() =>
  elegido.value && indice.value[elegido.value] === pagina.value
    ? elegido.value
    : articuloEnCurso(indice.value, pagina.value),
)
const indiceListo = computed(() => Object.keys(indice.value).length > 0)
const clave = computed(() =>
  ARTICULOS_CLAVE.map(([numero, titulo]) => ({
    numero,
    titulo,
    pagina: indice.value[numero] ?? null,
    activo: enCurso.value === numero,
  })),
)
const textoResultados = computed(() => {
  if (!resultados.value) return ''
  const n = resultados.value.length
  if (!n) return 'Sin coincidencias'
  return n === 1 ? '1 página con coincidencias' : `${n} páginas con coincidencias`
})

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

function irAArticulo(numero) {
  const destino = indice.value[numero]
  if (!destino) return
  elegido.value = numero
  irA(destino)
}

function buscar() {
  const { pagina: destino, resultados: encontrados } = buscarEnLey(
    consulta.value,
    textos.value,
    indice.value,
  )
  resultados.value = encontrados
  const numero = sinAcentos(consulta.value).match(/(\d+)\s*$/)
  if (!encontrados && numero) elegido.value = Number(numero[1])
  if (destino) irA(destino)
}

function abrirArticuloSolicitado() {
  if (props.articulo) irAArticulo(props.articulo)
}

async function dibujar() {
  if (!documento.value || !lienzo.value || !visor.value) return
  const hoja = await documento.value.getPage(pagina.value)
  const base = hoja.getViewport({ scale: 1 })
  const ancho = Math.min(visor.value.clientWidth, 1000) - 50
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
watch(() => props.articulo, abrirArticuloSolicitado)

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
    return
  }
  // El índice se arma después de mostrar la primera página para no retrasarla.
  textos.value = await extraerTextos(documento.value).catch(() => [])
  indice.value = indexarArticulos(textos.value)
  abrirArticuloSolicitado()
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
      <a :href="RUTA_LEY" download="ley-aduanera.pdf" class="descargar">
        <SevaIcon nombre="download-simple" :tamano="17" />
        Descargar PDF
      </a>
    </div>

    <div class="ley">
      <aside class="ley__lateral">
        <div class="buscador">
          <label for="buscar-ley" class="ley__etiqueta">Buscar en la ley</label>
          <form class="buscador__forma" role="search" @submit.prevent="buscar">
            <input
              id="buscar-ley"
              v-model="consulta"
              size="1"
              placeholder="Art. 67 o vinculación"
              class="buscador__campo"
            />
            <button type="submit" class="buscador__boton" aria-label="Buscar">
              <SevaIcon nombre="magnifying-glass" :tamano="18" />
            </button>
          </form>
          <div v-if="resultados" class="resultados">
            <span class="resultados__total" role="status">{{ textoResultados }}</span>
            <button
              v-for="r in resultados"
              :key="r.pagina"
              type="button"
              class="resultados__item"
              :class="{ 'resultados__item--activo': r.pagina === pagina }"
              @click="irA(r.pagina)"
            >
              <span class="resultados__pagina">p. {{ r.pagina }}</span> {{ r.fragmento }}
            </button>
          </div>
        </div>

        <nav class="clave" aria-label="Artículos clave">
          <span class="ley__etiqueta clave__titulo">Artículos clave</span>
          <button
            v-for="a in clave"
            :key="a.numero"
            type="button"
            class="clave__item"
            :class="{
              'clave__item--activo': a.activo,
              'clave__item--ausente': indiceListo && !a.pagina,
            }"
            :disabled="!a.pagina"
            :aria-current="a.activo ? 'true' : undefined"
            @click="irAArticulo(a.numero)"
          >
            <span class="clave__numero">{{ a.numero }}</span>
            <span class="clave__titulo-art">{{ a.titulo }}</span>
            <span class="clave__pagina">{{ a.pagina ? `p. ${a.pagina}` : '' }}</span>
          </button>
        </nav>
      </aside>

      <div class="ley__principal">
        <div class="barra" role="toolbar" aria-label="Controles del visor">
          <button
            type="button"
            class="control"
            aria-label="Página anterior"
            :disabled="pagina <= 1"
            @click="irA(pagina - 1)"
          >
            <SevaIcon nombre="caret-left" :tamano="17" />
          </button>
          <span class="barra__pagina">
            <input
              :value="pagina"
              aria-label="Página"
              inputmode="numeric"
              class="barra__numero"
              @change="irA(Number($event.target.value))"
            />
            <span>de</span>
            <span class="ley__total mono">{{ total || '–' }}</span>
          </span>
          <button
            type="button"
            class="control"
            aria-label="Página siguiente"
            :disabled="!total || pagina >= total"
            @click="irA(pagina + 1)"
          >
            <SevaIcon nombre="caret-right" :tamano="17" />
          </button>
          <span v-if="enCurso" class="barra__articulo">Art. {{ enCurso }}</span>

          <span class="barra__zoom">
            <button
              type="button"
              class="control"
              aria-label="Alejar"
              :disabled="zoom <= ZOOM_MIN"
              @click="alejar"
            >
              <SevaIcon nombre="minus" :tamano="16" />
            </button>
            <span class="ley__zoom">{{ porcentaje }}</span>
            <button
              type="button"
              class="control"
              aria-label="Acercar"
              :disabled="zoom >= ZOOM_MAX"
              @click="acercar"
            >
              <SevaIcon nombre="plus" :tamano="16" />
            </button>
            <button type="button" class="control" aria-label="Ajustar al ancho" @click="zoom = 1">
              <SevaIcon nombre="arrows-out-line-horizontal" :tamano="16" />
            </button>
          </span>
        </div>

        <div v-if="estado === 'error'" role="alert" class="ley__error">
          No se pudo cargar el PDF. {{ error }}
        </div>

        <div ref="visor" class="visor" :class="{ 'visor--ampliado': zoom > 1 }">
          <p v-if="estado === 'cargando'" class="visor__mensaje" role="status">
            Cargando la Ley Aduanera…
          </p>
          <canvas v-show="estado === 'listo'" ref="lienzo" class="visor__hoja" />
        </div>
      </div>
    </div>
  </section>
</template>

<style scoped>
.descargar {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  height: 40px;
  padding: 0 16px;
  border: 1px solid var(--seva-emerald-600);
  border-radius: var(--radius-sm);
  background: var(--bg-surface);
  color: var(--seva-emerald-700);
  font: var(--weight-semibold) 14px var(--font-body);
  text-decoration: none;
  white-space: nowrap;
}

.descargar:hover {
  background: var(--bg-tint);
}

.ley {
  display: grid;
  grid-template-columns: 260px minmax(0, 1fr);
  column-gap: 40px;
  row-gap: 24px;
  align-items: start;
}

.ley__lateral {
  display: grid;
  grid-template-columns: minmax(0, 1fr);
  align-content: start;
  gap: 28px;
  min-width: 0;
}

.ley__etiqueta {
  color: var(--fg-1);
  font: var(--weight-semibold) 14px var(--font-body);
}

.buscador {
  display: grid;
  gap: 10px;
}

.buscador__forma {
  display: flex;
  gap: 6px;
}

.buscador__campo {
  flex: 1;
  width: 100%;
  min-width: 0;
  height: 38px;
  padding: 0 10px;
  border: 1px solid var(--border-2);
  border-radius: var(--radius-sm);
  background: var(--bg-surface);
  color: var(--fg-1);
  font: var(--weight-regular) 14px var(--font-body);
  outline: none;
}

.buscador__campo:focus {
  border-color: var(--seva-emerald-600);
  box-shadow: 0 0 0 3px rgb(5 150 105 / 0.2);
}

.buscador__boton {
  display: grid;
  flex-shrink: 0;
  place-items: center;
  width: 38px;
  height: 38px;
  border: 0;
  border-radius: var(--radius-sm);
  background: var(--seva-forest-900);
  color: #fff;
  cursor: pointer;
}

.resultados {
  display: grid;
  gap: 2px;
  max-height: 240px;
  overflow-y: auto;
}

.resultados__total {
  padding: 2px 0 4px;
  color: var(--fg-2);
  font-size: 12px;
}

.resultados__item {
  padding: 6px 8px;
  border: 0;
  border-radius: 6px;
  background: transparent;
  color: var(--fg-2);
  font-size: 12px;
  line-height: 1.4;
  text-align: left;
  cursor: pointer;
}

.resultados__item--activo {
  background: var(--bg-tint);
}

.resultados__pagina {
  color: var(--seva-emerald-700);
  font-family: var(--font-mono);
  font-weight: var(--weight-semibold);
}

.clave {
  display: grid;
  gap: 4px;
}

.clave__titulo {
  margin-bottom: 6px;
}

.clave__item {
  display: grid;
  grid-template-columns: 36px minmax(0, 1fr) auto;
  gap: 8px;
  align-items: baseline;
  margin: 0 -10px;
  padding: 8px 10px;
  border: 0;
  border-radius: var(--radius-sm);
  background: transparent;
  text-align: left;
  cursor: pointer;
}

.clave__item:hover:not(:disabled) {
  background: var(--seva-slate-100);
}

.clave__item:disabled {
  cursor: default;
}

.clave__item--ausente {
  opacity: 0.45;
}

.clave__numero {
  color: var(--fg-3);
  font: var(--weight-semibold) 13px var(--font-mono);
}

.clave__titulo-art {
  color: var(--fg-1);
  font-size: 13px;
  line-height: 1.35;
}

.clave__pagina {
  color: var(--fg-3);
  font: var(--weight-regular) 11px var(--font-mono);
}

.clave__item--activo,
.clave__item--activo:hover:not(:disabled) {
  background: var(--bg-tint);
}

.clave__item--activo .clave__numero {
  color: var(--seva-emerald-700);
}

.clave__item--activo .clave__titulo-art {
  color: var(--seva-forest-900);
  font-weight: var(--weight-semibold);
}

.ley__principal {
  display: grid;
  gap: 14px;
  min-width: 0;
}

.barra {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 8px;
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
  cursor: pointer;
}

.control:disabled {
  color: var(--seva-slate-400);
  cursor: not-allowed;
}

.barra__pagina {
  display: flex;
  align-items: center;
  gap: 8px;
  color: var(--fg-2);
  font-size: 14px;
}

.barra__numero {
  width: 52px;
  height: 36px;
  border: 1px solid var(--border-2);
  border-radius: var(--radius-sm);
  color: var(--fg-1);
  font: var(--weight-medium) 14px var(--font-mono);
  text-align: center;
  outline: none;
}

.barra__numero:focus {
  border-color: var(--seva-emerald-600);
  box-shadow: var(--focus-ring);
}

.barra__articulo {
  margin-left: 8px;
  padding: 4px 10px;
  border-radius: 999px;
  background: var(--bg-pill-soft);
  color: var(--fg-2);
  font: var(--weight-medium) 12px var(--font-mono);
}

.barra__zoom {
  display: flex;
  align-items: center;
  gap: 6px;
  margin-left: auto;
}

.ley__zoom {
  width: 52px;
  color: var(--fg-2);
  font: var(--weight-medium) 13px var(--font-mono);
  text-align: center;
}

.ley__error {
  padding: 12px 16px;
  border: 1px solid var(--seva-error-border);
  border-radius: var(--radius-sm);
  background: var(--seva-error-bg);
  color: var(--seva-error-fg);
  font-size: 14px;
}

.visor {
  display: grid;
  align-items: start;
  justify-items: center;
  min-height: 520px;
  padding: 24px;
  overflow: auto;
  border: 1px solid var(--border-1);
  border-radius: var(--radius-lg);
  background: var(--seva-slate-100);
}

.visor--ampliado {
  justify-items: start;
}

.visor__hoja {
  background: #fff;
  box-shadow:
    0 1px 2px rgb(15 23 42 / 0.06),
    0 8px 24px rgb(15 23 42 / 0.06);
}

.visor__mensaje {
  display: flex;
  align-items: center;
  padding: 60px;
  color: var(--fg-2);
  font-size: 14px;
}

@media (max-width: 900px) {
  .ley {
    grid-template-columns: minmax(0, 1fr);
  }
}
</style>
