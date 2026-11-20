<script setup>
import { computed, nextTick, onBeforeUnmount, ref, watch } from 'vue'
import { RouterLink, useRoute } from 'vue-router'

import { obtenerAnalisis } from '@/api/analisis'
import { obtenerPreguntas } from '@/api/conocimiento'
import logo from '@/assets/marca/seva-logo.png'
import BaseAlert from '@/components/BaseAlert.vue'
import DesgloseCalculo from '@/components/analisis/DesgloseCalculo.vue'
import ListaRespuestas from '@/components/analisis/ListaRespuestas.vue'
import { ESTADOS, FUNDAMENTO_METODO, METODOS, citaCorta } from '@/utils/etiquetas'
import { formatearFecha } from '@/utils/fechas'
import { formatearMonto } from '@/utils/montos'
import { filasDeRevision } from '@/utils/recorrido'
import { datosDeOperacion, notasDelCaso } from '@/utils/valoracion'

// Dictamen imprimible (D7): todo el resultado en una sola página, sin menú. El PDF lo genera
// el navegador con "Guardar como PDF"; el título de la página (el folio) es el nombre sugerido.
const route = useRoute()
const analisis = ref(null)
const catalogo = ref({})
const error = ref('')
const tituloOriginal = document.title

const resultado = computed(() => analisis.value?.resultado)
const metodo = computed(() => analisis.value?.metodo_sugerido)
const folio = computed(() => analisis.value?.folio ?? `Análisis ${analisis.value?.id}`)
const datos = computed(() => datosDeOperacion(analisis.value))
const notas = computed(() => notasDelCaso(resultado.value))
const respuestas = computed(() =>
  filasDeRevision({
    respuestas: analisis.value?.entrada.respuestas ?? {},
    catalogo: catalogo.value,
    descartes: resultado.value?.metodos_descartados ?? [],
  }),
)

function imprimir() {
  window.print()
}

async function cargar(id) {
  error.value = ''
  try {
    const [leido, preguntas] = await Promise.all([
      obtenerAnalisis(id),
      obtenerPreguntas().catch(() => []),
    ])
    catalogo.value = Object.fromEntries(preguntas.map((p) => [p.hecho, p]))
    analisis.value = leido
    document.title = folio.value
    // "Descargar PDF" abre el dictamen con ?imprimir=1 para lanzar el diálogo de una vez.
    if (route.query.imprimir) {
      await nextTick()
      imprimir()
    }
  } catch (e) {
    error.value = e.message
  }
}

onBeforeUnmount(() => (document.title = tituloOriginal))
watch(() => route.params.id, cargar, { immediate: true })
</script>

<template>
  <div class="hoja">
    <div class="barra">
      <RouterLink :to="{ name: 'analisis', params: { id: route.params.id } }">
        Volver al detalle
      </RouterLink>
      <button type="button" class="barra__imprimir" :disabled="!analisis" @click="imprimir">
        Imprimir o guardar como PDF
      </button>
    </div>

    <BaseAlert v-if="error" tono="error" :titulo="error" />
    <p v-else-if="!analisis" class="suave">Cargando dictamen…</p>

    <article v-else class="dictamen">
      <header class="dictamen__encabezado">
        <img :src="logo" alt="SEVA" class="dictamen__logo" />
        <div class="dictamen__titulo">
          <p class="suave">Dictamen de valoración aduanera</p>
          <h1 class="mono">{{ folio }}</h1>
        </div>
        <dl class="dictamen__meta">
          <div>
            <dt>Estado</dt>
            <dd>{{ ESTADOS[analisis.estado] }}</dd>
          </div>
          <div>
            <dt>Fecha</dt>
            <dd>{{ formatearFecha(analisis.actualizado_en ?? analisis.creado_en) }}</dd>
          </div>
          <div>
            <dt>Base de conocimiento</dt>
            <dd class="mono">{{ analisis.version_base }}</dd>
          </div>
        </dl>
      </header>

      <section class="conclusion">
        <div>
          <p class="suave">{{ metodo === 1 ? 'Método aplicable' : 'Método sugerido' }}</p>
          <p class="conclusion__metodo">
            {{ metodo ? `Método ${metodo}, ${METODOS[metodo]}` : 'Método pendiente' }}
          </p>
          <p v-if="metodo" class="mono suave">{{ FUNDAMENTO_METODO[metodo] }}</p>
        </div>
        <div class="conclusion__valor">
          <p class="suave">Valor en aduana</p>
          <p class="conclusion__cifra">
            <template v-if="analisis.valor_aduana_mxn">
              $ {{ formatearMonto(analisis.valor_aduana_mxn) }} <span class="mono">MXN</span>
            </template>
            <template v-else>Sin cálculo</template>
          </p>
        </div>
      </section>

      <section class="seccion">
        <h2>Datos de la operación</h2>
        <dl class="datos">
          <div v-for="dato in datos" :key="dato.clave">
            <dt>{{ dato.clave }}</dt>
            <dd :class="{ mono: dato.mono }">{{ dato.valor }}</dd>
          </div>
        </dl>
      </section>

      <section v-if="resultado?.traza.length" class="seccion">
        <h2>Explicación</h2>
        <ol class="lista">
          <li v-for="paso in resultado.traza" :key="paso.orden">
            <span
              ><strong>{{ paso.nombre }}.</strong> {{ paso.explicacion }}</span
            >
            <span class="mono suave">{{ citaCorta(paso.fundamento) }}</span>
          </li>
        </ol>
      </section>

      <section v-if="respuestas.length" class="seccion">
        <h2>Respuestas de aplicabilidad</h2>
        <ListaRespuestas :filas="respuestas" />
      </section>

      <section v-if="resultado" class="seccion">
        <h2>Cálculo</h2>
        <DesgloseCalculo :resultado="resultado" :factura="analisis.entrada.factura" fijo />
      </section>

      <section v-if="notas.length" class="seccion">
        <h2>Notas del caso</h2>
        <ul class="lista">
          <li v-for="(nota, i) in notas" :key="i">
            <span>{{ nota.texto }}</span>
            <span class="mono suave">{{ citaCorta(nota.fundamento) }}</span>
          </li>
        </ul>
      </section>
    </article>
  </div>
</template>

<style scoped>
.hoja {
  max-width: 860px;
  min-height: 100vh;
  margin: 0 auto;
  padding: 32px 40px 64px;
  background: var(--bg-surface);
}

.suave {
  color: var(--fg-2);
}

.barra {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 32px;
  font-size: 14px;
}

.barra a {
  color: var(--seva-emerald-700);
}

.barra__imprimir {
  height: 40px;
  padding: 0 16px;
  border: 0;
  border-radius: var(--radius-sm);
  background: var(--seva-forest-900);
  color: #fff;
  font: var(--weight-semibold) 14px var(--font-body);
  cursor: pointer;
}

.dictamen {
  display: grid;
  gap: 28px;
}

.dictamen__encabezado {
  display: grid;
  grid-template-columns: auto minmax(0, 1fr) auto;
  gap: 20px;
  align-items: center;
  padding-bottom: 20px;
  border-bottom: 2px solid var(--seva-forest-900);
}

.dictamen__logo {
  width: auto;
  height: 52px;
}

.dictamen__titulo h1 {
  font-size: 26px;
}

.dictamen__meta {
  display: grid;
  gap: 2px;
  margin: 0;
  font-size: 13px;
}

.dictamen__meta div {
  display: flex;
  justify-content: space-between;
  gap: 12px;
}

.dictamen__meta dt {
  color: var(--fg-2);
}

.dictamen__meta dd {
  margin: 0;
}

.conclusion {
  display: flex;
  align-items: flex-end;
  justify-content: space-between;
  gap: 24px;
}

.conclusion__metodo {
  color: var(--seva-forest-900);
  font: var(--weight-bold) 22px/1.2 var(--font-display);
}

.conclusion__valor {
  text-align: right;
}

.conclusion__cifra {
  color: var(--seva-forest-900);
  font: var(--weight-bold) 26px/1.2 var(--font-display);
  white-space: nowrap;
}

.conclusion__cifra .mono {
  font-size: 14px;
}

.seccion {
  display: grid;
  gap: 10px;
  break-inside: avoid-page;
}

.seccion h2 {
  font-size: 17px;
}

.datos {
  display: grid;
  grid-template-columns: 1fr 1fr;
  column-gap: 32px;
  margin: 0;
}

.datos div {
  display: grid;
  grid-template-columns: 150px minmax(0, 1fr);
  gap: 12px;
  padding: 7px 0;
  border-bottom: 1px solid var(--border-1);
  font-size: 13px;
}

.datos dt {
  color: var(--fg-2);
}

.datos dd {
  margin: 0;
}

.lista {
  margin: 0;
  padding: 0;
  border-top: 1px solid var(--border-1);
  list-style: none;
}

.lista li {
  display: grid;
  grid-template-columns: minmax(0, 1fr) auto;
  gap: 12px;
  align-items: baseline;
  padding: 7px 0;
  border-bottom: 1px solid var(--border-1);
  font-size: 13px;
  line-height: 1.45;
}

.lista .mono {
  font-size: 11px;
  white-space: nowrap;
}

@media print {
  @page {
    margin: 16mm 14mm;
  }

  .hoja {
    max-width: none;
    padding: 0;
  }

  .barra {
    display: none;
  }
}
</style>
