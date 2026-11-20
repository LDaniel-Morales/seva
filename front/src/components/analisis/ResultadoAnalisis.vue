<script setup>
import { computed, ref } from 'vue'

import BaseTabs from '@/components/BaseTabs.vue'
import CitaLey from '@/components/CitaLey.vue'
import DesgloseCalculo from './DesgloseCalculo.vue'
import { FUNDAMENTO_METODO, METODOS, citaCorta } from '@/utils/etiquetas'
import { formatearMonto } from '@/utils/montos'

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

        <DesgloseCalculo
          v-else-if="activa === 'calculo'"
          :resultado="resultado"
          :factura="factura"
        />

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
