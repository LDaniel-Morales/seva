<script setup>
import { computed, ref, watch } from 'vue'
import { RouterLink, useRoute } from 'vue-router'

import { obtenerAnalisis, obtenerBitacora } from '@/api/analisis'
import { obtenerPreguntas } from '@/api/conocimiento'
import BaseAlert from '@/components/BaseAlert.vue'
import BasePill from '@/components/BasePill.vue'
import BaseTabs from '@/components/BaseTabs.vue'
import CitaLey from '@/components/CitaLey.vue'
import DesgloseCalculo from '@/components/analisis/DesgloseCalculo.vue'
import ListaRespuestas from '@/components/analisis/ListaRespuestas.vue'
import { useSesionStore } from '@/stores/sesion'
import { ESTADOS, METODOS, citaCorta } from '@/utils/etiquetas'
import { formatearFecha, formatearFechaCorta } from '@/utils/fechas'
import { formatearMonto } from '@/utils/montos'
import { filasDeRevision } from '@/utils/recorrido'

// Detalle de una valoración tal como se generó (prototipo): encabezado con método y valor, y
// pestañas Resumen, Respuestas, Cálculo y, para el admin, Bitácora.
const route = useRoute()
const sesion = useSesionStore()

const analisis = ref(null)
const cargando = ref(true)
const error = ref('')
const catalogo = ref({})
const bitacora = ref(null)
const errorBitacora = ref('')
const pestana = ref('resumen')

const resultado = computed(() => analisis.value?.resultado)
const entrada = computed(() => analisis.value?.entrada ?? {})
const factura = computed(() => entrada.value.factura ?? {})
const operacion = computed(() => entrada.value.operacion ?? {})
const metodo = computed(() => analisis.value?.metodo_sugerido)
const esPropio = computed(() => analisis.value?.usuario_id === sesion.usuario?.id)
const folio = computed(() => analisis.value?.folio ?? `Análisis ${analisis.value?.id}`)
const volver = computed(() => (sesion.esAdmin ? 'Historial general' : 'Mis valoraciones'))

const pestanas = computed(() =>
  [
    { id: 'resumen', texto: 'Resumen' },
    { id: 'respuestas', texto: 'Respuestas' },
    { id: 'calculo', texto: 'Cálculo' },
    sesion.esAdmin && { id: 'bitacora', texto: 'Bitácora' },
  ].filter(Boolean),
)

const datos = computed(() => {
  const f = factura.value
  const o = operacion.value
  const tipoCambio = entrada.value.respuestas?.tipo_cambio
  return [
    { clave: 'RFC del importador', valor: o.rfc_importador, mono: true },
    { clave: 'Fracción arancelaria', valor: o.fraccion_arancelaria, mono: true },
    { clave: 'Mercancía', valor: o.descripcion_mercancia },
    {
      clave: 'Precio pagado',
      valor: f.precio_total && `${formatearMonto(f.precio_total)} ${f.moneda}`,
      mono: true,
    },
    { clave: 'Incoterm', valor: f.incoterm, mono: true },
    { clave: 'Fecha de entrada', valor: o.fecha_entrada && fechaIso(o.fecha_entrada), mono: true },
    { clave: 'Tipo de cambio', valor: tipoCambio && formatearMonto(tipoCambio, 4), mono: true },
    {
      clave: 'Fecha de la factura',
      valor: f.fecha_factura && fechaIso(f.fecha_factura),
      mono: true,
    },
    {
      clave: 'Embalaje facturado',
      valor: f.embalaje_en_factura && formatearMonto(f.embalaje_en_factura),
      mono: true,
    },
    {
      clave: 'Origen preferencial',
      valor:
        f.origen_preferencial_declarado == null
          ? null
          : f.origen_preferencial_declarado
            ? 'Sí'
            : 'No',
    },
    { clave: 'Partidas', valor: f.partidas?.length ? String(f.partidas.length) : null, mono: true },
    { clave: 'Versión de la base', valor: analisis.value?.version_base, mono: true },
  ].map((d) => ({ ...d, valor: d.valor || '—' }))
})

const notas = computed(() => [
  ...(resultado.value?.metodos_descartados ?? []).map((d) => ({
    texto: `Método ${d.metodo} descartado. ${d.motivo}`,
    fundamento: d.fundamento,
  })),
  ...(resultado.value?.notas ?? []),
])

const respuestas = computed(() =>
  filasDeRevision({
    respuestas: entrada.value.respuestas ?? {},
    catalogo: catalogo.value,
    descartes: resultado.value?.metodos_descartados ?? [],
  }),
)

// Las fechas del contrato son "AAAA-MM-DD": se muestran sin pasar por la zona horaria.
function fechaIso(texto) {
  const [anio, mes, dia] = String(texto).split('-')
  return `${dia}/${mes}/${anio}`
}

async function cargar(id) {
  cargando.value = true
  error.value = ''
  bitacora.value = null
  pestana.value = 'resumen'
  try {
    analisis.value = await obtenerAnalisis(id)
  } catch (e) {
    error.value = e.message
  } finally {
    cargando.value = false
  }
}

watch(pestana, async (actual) => {
  if (actual !== 'bitacora' || bitacora.value) return
  errorBitacora.value = ''
  try {
    bitacora.value = await obtenerBitacora(analisis.value.id)
  } catch (e) {
    errorBitacora.value = e.message
  }
})

obtenerPreguntas()
  .then((lista) => (catalogo.value = Object.fromEntries(lista.map((p) => [p.hecho, p]))))
  .catch(() => {})

watch(() => route.params.id, cargar, { immediate: true })
</script>

<template>
  <section>
    <p v-if="cargando" class="suave">Cargando…</p>
    <BaseAlert v-else-if="error" tono="error" :titulo="error" />

    <template v-else-if="analisis">
      <nav class="ruta" aria-label="Ruta">
        <RouterLink :to="{ name: 'historial' }">{{ volver }}</RouterLink>
        <span aria-hidden="true">/</span>
        <span class="mono" aria-current="page">{{ folio }}</span>
      </nav>

      <header class="encabezado">
        <div class="encabezado__datos">
          <div class="encabezado__titulo">
            <h1 class="mono-titulo">{{ folio }}</h1>
            <BasePill :variante="analisis.estado === 'completo' ? 'exito' : 'info'">
              {{ ESTADOS[analisis.estado] }}
            </BasePill>
            <BasePill v-if="!esPropio">Solo lectura</BasePill>
          </div>
          <p class="encabezado__metodo">
            {{ metodo ? `Método ${metodo}, ${METODOS[metodo]}` : 'Método pendiente' }}
          </p>
          <p class="suave">
            {{ operacion.descripcion_mercancia ?? '—' }} ·
            {{ formatearFechaCorta(analisis.creado_en) }}
          </p>
        </div>
        <div class="encabezado__valor">
          <span class="suave">Valor en aduana</span>
          <span class="cifra" :class="{ 'cifra--sin': !analisis.valor_aduana_mxn }">
            <template v-if="analisis.valor_aduana_mxn">
              $ {{ formatearMonto(analisis.valor_aduana_mxn) }} <span class="mono">MXN</span>
            </template>
            <template v-else>Sin cálculo</template>
          </span>
          <RouterLink
            v-if="analisis.estado === 'borrador' && esPropio"
            :to="{ name: 'continuar-analisis', params: { id: analisis.id } }"
            class="continuar"
          >
            Continuar valoración
          </RouterLink>
        </div>
      </header>

      <BaseTabs v-model="pestana" :pestanas="pestanas" etiqueta="Detalle de la valoración">
        <template #default="{ activa }">
          <div v-if="activa === 'resumen'" class="resumen">
            <div class="bloque">
              <h2 class="bloque__titulo">Datos de la operación</h2>
              <dl class="datos">
                <div v-for="dato in datos" :key="dato.clave">
                  <dt>{{ dato.clave }}</dt>
                  <dd :class="{ mono: dato.mono }">{{ dato.valor }}</dd>
                </div>
              </dl>
            </div>
            <div class="bloque">
              <h2 class="bloque__titulo">Explicación</h2>
              <ol v-if="resultado?.traza.length" class="traza">
                <li v-for="paso in resultado.traza" :key="paso.orden">
                  <span>
                    <strong>{{ paso.nombre }}.</strong> {{ paso.explicacion }}
                  </span>
                  <CitaLey :cita="citaCorta(paso.fundamento)" :completo="paso.fundamento" />
                </li>
              </ol>
              <p v-else class="suave">Aún no hay reglas aplicadas.</p>

              <template v-if="notas.length">
                <h3 class="bloque__subtitulo">Notas del caso</h3>
                <ul class="traza">
                  <li v-for="(nota, i) in notas" :key="i">
                    <span>{{ nota.texto }}</span>
                    <CitaLey :cita="citaCorta(nota.fundamento)" :completo="nota.fundamento" />
                  </li>
                </ul>
              </template>
            </div>
          </div>

          <template v-else-if="activa === 'respuestas'">
            <ListaRespuestas v-if="respuestas.length" :filas="respuestas" />
            <p v-else class="suave vacio">
              Esta valoración aún no tiene respuestas de aplicabilidad.
            </p>
          </template>

          <DesgloseCalculo
            v-else-if="activa === 'calculo' && resultado"
            :resultado="resultado"
            :factura="factura"
          />

          <template v-else-if="activa === 'bitacora'">
            <BaseAlert v-if="errorBitacora" tono="error" :titulo="errorBitacora" />
            <p v-else-if="!bitacora" class="suave">Cargando bitácora…</p>
            <div v-else class="tabla">
              <table aria-label="Bitácora">
                <thead>
                  <tr>
                    <th scope="col">Cuándo</th>
                    <th scope="col">Quién</th>
                    <th scope="col">Qué</th>
                    <th scope="col">Cómo</th>
                  </tr>
                </thead>
                <tbody>
                  <tr v-for="(evento, i) in bitacora" :key="i">
                    <td class="mono suave">{{ formatearFecha(evento.creado_en) }}</td>
                    <td :class="{ 'quien--seva': evento.quien === 'SEVA' }">{{ evento.quien }}</td>
                    <td>{{ evento.que }}</td>
                    <td class="suave">{{ evento.como }}</td>
                  </tr>
                </tbody>
              </table>
            </div>
          </template>
        </template>
      </BaseTabs>
    </template>
  </section>
</template>

<style scoped>
.suave {
  color: var(--fg-2);
}

.ruta {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 18px;
  color: var(--fg-2);
  font-size: 14px;
}

.ruta a {
  color: var(--seva-emerald-700);
  text-decoration: underline;
  text-underline-offset: 3px;
}

.ruta .mono {
  color: var(--fg-1);
}

.encabezado {
  display: flex;
  align-items: flex-end;
  justify-content: space-between;
  gap: 32px;
  padding-bottom: 28px;
  border-bottom: 1px solid var(--border-1);
}

.encabezado__datos {
  display: grid;
  gap: 10px;
}

.encabezado__titulo {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 12px;
}

.mono-titulo {
  font-size: 30px;
}

.encabezado__metodo {
  font-size: 17px;
  font-weight: var(--weight-medium);
}

.encabezado__valor {
  display: grid;
  flex-shrink: 0;
  justify-items: end;
  gap: 6px;
}

.cifra {
  color: var(--seva-forest-900);
  font: var(--weight-bold) 30px/1.1 var(--font-display);
  letter-spacing: var(--tracking-tight);
  white-space: nowrap;
}

.cifra .mono {
  font-size: 15px;
  font-weight: var(--weight-medium);
}

.cifra--sin {
  color: var(--fg-2);
}

.continuar {
  display: inline-flex;
  align-items: center;
  height: 42px;
  margin-top: 8px;
  padding: 0 18px;
  border-radius: var(--radius-sm);
  background: var(--seva-forest-900);
  color: #fff;
  font: var(--weight-semibold) 14px var(--font-body);
  text-decoration: none;
}

.continuar:hover {
  background: var(--seva-forest-800);
}

.resumen {
  display: grid;
  grid-template-columns: minmax(0, 1fr) minmax(0, 1fr);
  gap: 56px;
  align-items: start;
}

.bloque {
  display: grid;
  gap: 14px;
}

.bloque__titulo {
  font-size: 18px;
}

.bloque__subtitulo {
  margin-top: 10px;
  font-size: 15px;
}

.datos {
  margin: 0;
  border-top: 1px solid var(--border-1);
}

.datos div {
  display: grid;
  grid-template-columns: 180px minmax(0, 1fr);
  gap: 16px;
  padding: 11px 0;
  border-bottom: 1px solid var(--border-1);
}

.datos dt {
  color: var(--fg-2);
  font-size: 14px;
}

.datos dd {
  margin: 0;
  font-size: 15px;
}

.traza {
  display: grid;
  margin: 0;
  padding: 0;
  border-top: 1px solid var(--border-1);
  list-style: none;
}

.traza li {
  display: grid;
  grid-template-columns: minmax(0, 1fr) auto;
  gap: 12px;
  align-items: baseline;
  padding: 10px 0;
  border-bottom: 1px solid var(--border-1);
  font-size: 14px;
  line-height: 1.5;
}

.vacio {
  padding: 32px 0;
}

.tabla {
  overflow-x: auto;
  border: 1px solid var(--border-1);
  border-radius: var(--radius-lg);
  background: var(--bg-surface);
}

table {
  width: 100%;
  border-collapse: collapse;
  font-size: 14px;
}

th {
  padding: 12px 16px;
  background: var(--seva-forest-900);
  color: #fff;
  font: var(--weight-semibold) 13px var(--font-body);
  text-align: left;
}

td {
  padding: 13px 16px;
  border-top: 1px solid var(--border-1);
  vertical-align: baseline;
}

td.mono {
  font-size: 13px;
  white-space: nowrap;
}

.quien--seva {
  color: var(--seva-emerald-700);
  font-weight: var(--weight-semibold);
}

@media (max-width: 1000px) {
  .resumen {
    grid-template-columns: minmax(0, 1fr);
    gap: 32px;
  }

  .encabezado {
    flex-direction: column;
    align-items: flex-start;
  }

  .encabezado__valor {
    justify-items: start;
  }
}
</style>
