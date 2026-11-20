<script setup>
import { computed, ref } from 'vue'

import BaseTabs from '@/components/BaseTabs.vue'
import CitaLey from '@/components/CitaLey.vue'
import { FUNDAMENTO_METODO, METODOS, citaCorta } from '@/utils/etiquetas'
import { formatearMonto, sumarMontos } from '@/utils/montos'

// Resultado tal como se generó. Arriba, el método y el valor; abajo, en submenús, la
// explicación (reglas aplicadas en orden), el cálculo, las notas y los datos de la factura.
const props = defineProps({
  resultado: { type: Object, required: true },
  entrada: { type: Object, default: null },
})

const metodo = computed(() => props.resultado.metodo_sugerido)
const valor = computed(() => props.resultado.valor_aduana)
const factura = computed(() => props.entrada?.factura)
const notas = computed(() => [
  ...props.resultado.metodos_descartados.map((d) => ({
    texto: `Método ${d.metodo} descartado. ${d.motivo}`,
    fundamento: d.fundamento,
  })),
  ...props.resultado.notas,
])

const pestanas = computed(() =>
  [
    { id: 'explicacion', texto: 'Explicación' },
    { id: 'calculo', texto: 'Cálculo' },
    notas.value.length && { id: 'notas', texto: 'Notas' },
    factura.value && { id: 'factura', texto: 'Datos de la factura' },
  ].filter(Boolean),
)
const pestana = ref('explicacion')
// Los incrementables se muestran como una sola fila con su suma; se despliegan al pedirlo.
const verIncrementables = ref(false)
const notaSinCalculo = computed(() =>
  metodo.value === 6 ? props.resultado.notas.find((n) => n.regla?.startsWith('CM-M6')) : null,
)

const filasCalculo = computed(() => {
  if (!valor.value) return []
  const filas = []
  if (factura.value) {
    filas.push({
      signo: '',
      concepto: 'Precio pagado',
      cita: 'Art. 64 LA',
      importe: `${formatearMonto(factura.value.precio_total)} ${valor.value.moneda}`,
    })
  }
  const incrementables = props.resultado.incrementables
  if (incrementables.length) {
    filas.push({
      signo: '+',
      concepto: `Incrementables (${incrementables.length})`,
      cita: 'Art. 65 LA',
      importe: formatearMonto(sumarMontos(incrementables.map((a) => a.monto))),
      plegable: true,
    })
    if (verIncrementables.value) {
      for (const ajuste of incrementables) {
        filas.push({
          signo: '',
          concepto: ajuste.descripcion,
          cita: citaCorta(ajuste.fundamento),
          importe: formatearMonto(ajuste.monto),
          detalle: true,
        })
      }
    }
  }
  for (const ajuste of props.resultado.no_integrables) {
    const cita = citaCorta(ajuste.fundamento)
    filas.push({
      signo: '−',
      concepto: ajuste.descripcion,
      cita,
      importe: formatearMonto(ajuste.monto),
    })
  }
  filas.push({
    signo: '=',
    concepto: 'Subtotal',
    importe: `${formatearMonto(valor.value.moneda_factura)} ${valor.value.moneda}`,
    fuerte: true,
  })
  if (valor.value.tipo_cambio) {
    filas.push({
      signo: '×',
      concepto: 'Tipo de cambio',
      cita: 'Art. 56 LA',
      importe: formatearMonto(valor.value.tipo_cambio, 4),
    })
  }
  return filas
})

function siNo(dato) {
  if (dato === undefined || dato === null) return '—'
  return dato ? 'Sí' : 'No'
}
</script>

<template>
  <div class="resultado">
    <header class="resultado__encabezado">
      <div class="resultado__metodo">
        <span class="resultado__etiqueta">
          {{ metodo === 1 ? 'Método aplicable' : 'Método sugerido' }}
        </span>
        <h2 class="resultado__nombre">Método {{ metodo }}, {{ METODOS[metodo] }}</h2>
        <CitaLey :cita="FUNDAMENTO_METODO[metodo]" class="resultado__base" />
      </div>
      <div class="resultado__valor">
        <span class="resultado__valor-etiqueta">Valor en aduana</span>
        <span v-if="valor?.mxn" class="resultado__cifra">
          $ {{ formatearMonto(valor.mxn) }} <span class="mono">MXN</span>
        </span>
        <span v-else class="resultado__cifra resultado__cifra--sin">Sin cálculo</span>
      </div>
    </header>

    <BaseTabs v-model="pestana" :pestanas="pestanas" etiqueta="Detalle del resultado">
      <template #default="{ activa }">
        <ol v-if="activa === 'explicacion'" class="lineas explicacion">
          <li v-for="paso in resultado.traza" :key="paso.orden" class="explicacion__paso">
            <span class="mono explicacion__numero">{{ paso.orden }}</span>
            <span>
              <span class="explicacion__nombre">{{ paso.nombre }}.</span>
              {{ paso.explicacion }}
            </span>
            <CitaLey :cita="citaCorta(paso.fundamento)" :completo="paso.fundamento" />
          </li>
        </ol>

        <template v-else-if="activa === 'calculo'">
          <div v-if="valor" class="calculo" role="table" aria-label="Desglose del cálculo">
            <div class="calculo__fila calculo__fila--encabezado" role="row">
              <span role="columnheader" />
              <span role="columnheader">Concepto</span>
              <span role="columnheader">Importe</span>
            </div>
            <div
              v-for="(fila, i) in filasCalculo"
              :key="i"
              class="calculo__fila"
              :class="{
                'calculo__fila--fuerte': fila.fuerte,
                'calculo__fila--detalle': fila.detalle,
              }"
              role="row"
            >
              <span class="mono calculo__signo" role="cell">{{ fila.signo }}</span>
              <span role="cell">
                <button
                  v-if="fila.plegable"
                  type="button"
                  class="calculo__plegar"
                  :aria-expanded="verIncrementables"
                  @click="verIncrementables = !verIncrementables"
                >
                  {{ fila.concepto }}
                  <span class="calculo__plegar-texto">
                    {{ verIncrementables ? 'Ocultar' : 'Ver detalle' }}
                  </span>
                </button>
                <template v-else>{{ fila.concepto }}</template>
                <CitaLey v-if="fila.cita" :cita="fila.cita" class="calculo__cita" />
              </span>
              <span class="mono calculo__importe" role="cell">{{ fila.importe }}</span>
            </div>
            <div class="calculo__fila calculo__fila--total" role="row">
              <span class="mono calculo__signo" role="cell">=</span>
              <span role="cell">Valor en aduana</span>
              <span class="mono calculo__importe" role="cell">
                {{ formatearMonto(valor.mxn) }} MXN
              </span>
            </div>
          </div>
          <div v-else class="lineas sin-calculo">
            <p>
              SEVA sugiere el método aplicable. El valor se determina con la información que exige
              ese método y no se calcula.
            </p>
            <p v-if="notaSinCalculo">{{ notaSinCalculo.texto }}</p>
          </div>
        </template>

        <ul v-else-if="activa === 'notas'" class="lineas notas">
          <li v-for="(nota, i) in notas" :key="i" class="notas__nota">
            <span>{{ nota.texto }}</span>
            <CitaLey :cita="citaCorta(nota.fundamento)" :completo="nota.fundamento" />
          </li>
        </ul>

        <dl v-else-if="activa === 'factura' && factura" class="lineas datos">
          <div>
            <dt>Precio pagado</dt>
            <dd class="mono">{{ formatearMonto(factura.precio_total) }} {{ factura.moneda }}</dd>
          </div>
          <div>
            <dt>Incoterm</dt>
            <dd class="mono">{{ factura.incoterm }}</dd>
          </div>
          <div>
            <dt>Fecha de la factura</dt>
            <dd class="mono">{{ factura.fecha_factura ?? '—' }}</dd>
          </div>
          <div>
            <dt>Embalaje facturado</dt>
            <dd class="mono">{{ formatearMonto(factura.embalaje_en_factura) }}</dd>
          </div>
          <div>
            <dt>Origen preferencial declarado</dt>
            <dd>{{ siNo(factura.origen_preferencial_declarado) }}</dd>
          </div>
          <div v-if="factura.partidas?.length">
            <dt>Partidas</dt>
            <dd class="mono">{{ factura.partidas.length }}</dd>
          </div>
        </dl>
      </template>
    </BaseTabs>
  </div>
</template>

<style scoped>
.resultado {
  display: grid;
  gap: 28px;
}

.resultado__encabezado {
  display: flex;
  align-items: flex-end;
  justify-content: space-between;
  gap: var(--space-8);
  padding-bottom: 28px;
  border-bottom: 1px solid var(--border-1);
}

.resultado__metodo {
  display: grid;
  gap: 10px;
}

.resultado__etiqueta {
  color: var(--fg-accent);
  font: var(--weight-semibold) 14px var(--font-body);
}

.resultado__nombre {
  color: var(--seva-forest-900);
  font-size: 34px;
  line-height: 1.1;
  letter-spacing: var(--tracking-display);
}

.resultado__base {
  justify-self: start;
  font-size: 13px;
}

.resultado__valor {
  display: grid;
  flex-shrink: 0;
  justify-items: end;
  gap: 6px;
}

.resultado__valor-etiqueta {
  color: var(--fg-2);
  font-size: 14px;
}

.resultado__cifra {
  color: var(--seva-forest-900);
  font: var(--weight-bold) 34px/1.1 var(--font-display);
  letter-spacing: var(--tracking-tight);
  font-variant-numeric: tabular-nums;
  white-space: nowrap;
}

.resultado__cifra .mono {
  font-size: 16px;
  font-weight: var(--weight-medium);
}

.resultado__cifra--sin {
  color: var(--fg-2);
}

/* Listas separadas por líneas, sin cajas. */
.lineas {
  margin: 0;
  padding: 0;
  border-top: 1px solid var(--border-1);
  list-style: none;
}

.explicacion__paso,
.notas__nota {
  display: grid;
  grid-template-columns: 28px minmax(0, 1fr) auto;
  gap: var(--space-3);
  align-items: baseline;
  padding: 12px 0;
  border-bottom: 1px solid var(--border-1);
}

.notas__nota {
  grid-template-columns: minmax(0, 1fr) auto;
}

.explicacion__numero {
  color: var(--seva-emerald-700);
  font-size: 12px;
  font-weight: var(--weight-semibold);
}

.explicacion__nombre {
  font-weight: var(--weight-semibold);
}

.calculo {
  max-width: 640px;
  overflow: hidden;
  border: 1px solid var(--border-1);
  border-radius: var(--radius-lg);
  background: var(--bg-surface);
}

.calculo__fila {
  display: grid;
  grid-template-columns: 28px minmax(0, 1fr) auto;
  gap: var(--space-3);
  align-items: baseline;
  padding: 11px 20px;
  border-top: 1px solid var(--border-1);
  font-size: 14px;
}

.calculo__fila--encabezado {
  border-top: 0;
  background: var(--seva-forest-900);
  color: #fff;
  font-size: 13px;
  font-weight: var(--weight-semibold);
}

.calculo__fila--fuerte {
  font-weight: var(--weight-semibold);
}

.calculo__fila--total {
  padding: 16px 20px;
  border-top-color: var(--seva-mint-200);
  background: var(--seva-mint-50);
  color: var(--seva-forest-900);
  font-weight: var(--weight-bold);
}

.calculo__signo {
  color: var(--seva-emerald-700);
  font-weight: var(--weight-semibold);
}

.calculo__cita {
  display: block;
  margin-top: 2px;
}

.calculo__fila--detalle {
  padding-top: 8px;
  padding-bottom: 8px;
  border-top-style: dashed;
  color: var(--fg-2);
  font-size: 13px;
}

.calculo__fila--detalle > span:nth-child(2) {
  padding-left: 14px;
}

.calculo__plegar {
  padding: 0;
  border: 0;
  background: transparent;
  color: inherit;
  font: inherit;
  text-align: left;
  cursor: pointer;
}

.calculo__plegar-texto {
  margin-left: 8px;
  color: var(--seva-emerald-700);
  font-size: 13px;
  font-weight: var(--weight-medium);
  text-decoration: underline;
  text-underline-offset: 3px;
}

.calculo__importe {
  text-align: right;
  font-variant-numeric: tabular-nums;
  white-space: nowrap;
}

.calculo__fila--total .calculo__importe {
  font-size: 16px;
}

.sin-calculo {
  display: grid;
  gap: 12px;
  max-width: 640px;
  padding-top: 14px;
  color: var(--fg-2);
}

.datos {
  display: grid;
  max-width: 640px;
}

.datos div {
  display: grid;
  grid-template-columns: 240px minmax(0, 1fr);
  gap: var(--space-4);
  padding: 12px 0;
  border-bottom: 1px solid var(--border-1);
}

.datos dt {
  color: var(--fg-2);
}

.datos dd {
  margin: 0;
}
</style>
