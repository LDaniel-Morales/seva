<script setup>
import { computed } from 'vue'

import BaseCard from '@/components/BaseCard.vue'
import { CAPAS, METODOS } from '@/utils/etiquetas'
import { formatearMonto } from '@/utils/montos'

// Resultado del análisis tal como se generó: método, valor, desglose, descartes, notas,
// datos de la factura y la explicación paso a paso (traza) con su fundamento.
const props = defineProps({
  resultado: { type: Object, required: true },
  entrada: { type: Object, default: null },
})

const metodo = computed(() => props.resultado.metodo_sugerido)
const valor = computed(() => props.resultado.valor_aduana)
const factura = computed(() => props.entrada?.factura)

function siNo(valor) {
  if (valor === undefined || valor === null) return '—'
  return valor ? 'Sí' : 'No'
}
</script>

<template>
  <div class="resumen">
    <BaseCard eyebrow="Resultado • Método sugerido" class="resumen__metodo">
      <p class="metodo">
        <span class="metodo__numero">Método {{ metodo }}</span>
        <span class="metodo__nombre">{{ METODOS[metodo] }}</span>
      </p>
      <p v-if="metodo !== 1" class="resumen__aviso">
        Para los métodos 2 a 6, SEVA sugiere el método y su fundamento; el valor se determina
        aparte.
      </p>
    </BaseCard>

    <BaseCard v-if="valor" eyebrow="Capa 2 • Valor en aduana">
      <dl class="valor">
        <div>
          <dt>Moneda de la factura ({{ valor.moneda }})</dt>
          <dd>{{ formatearMonto(valor.moneda_factura) }}</dd>
        </div>
        <div v-if="valor.tipo_cambio">
          <dt>Tipo de cambio</dt>
          <dd>{{ formatearMonto(valor.tipo_cambio, 4) }}</dd>
        </div>
        <div class="valor__mxn">
          <dt>Valor en aduana (MXN)</dt>
          <dd>$ {{ formatearMonto(valor.mxn) }}</dd>
        </div>
      </dl>
      <table v-if="resultado.incrementables.length || resultado.no_integrables.length">
        <caption>
          Ajustes al precio pagado
        </caption>
        <tbody>
          <tr v-for="ajuste in resultado.incrementables" :key="`+${ajuste.concepto}`">
            <th scope="row">+ {{ ajuste.descripcion }}</th>
            <td>{{ formatearMonto(ajuste.monto) }}</td>
          </tr>
          <tr v-for="ajuste in resultado.no_integrables" :key="`-${ajuste.concepto}`">
            <th scope="row">− {{ ajuste.descripcion }}</th>
            <td>{{ formatearMonto(ajuste.monto) }}</td>
          </tr>
        </tbody>
      </table>
    </BaseCard>

    <BaseCard v-if="resultado.metodos_descartados.length" eyebrow="Métodos descartados">
      <ul class="lista">
        <li v-for="descarte in resultado.metodos_descartados" :key="descarte.metodo">
          <strong>Método {{ descarte.metodo }} · {{ METODOS[descarte.metodo] }}.</strong>
          {{ descarte.motivo }}
          <small>{{ descarte.fundamento }}</small>
        </li>
      </ul>
    </BaseCard>

    <BaseCard v-if="resultado.notas.length" eyebrow="Notas">
      <ul class="lista">
        <li v-for="(nota, indice) in resultado.notas" :key="indice">
          {{ nota.texto }}
          <small>{{ nota.fundamento }}</small>
        </li>
      </ul>
    </BaseCard>

    <BaseCard v-if="factura" eyebrow="Datos de la factura">
      <dl class="datos">
        <div>
          <dt>Total</dt>
          <dd>{{ formatearMonto(factura.precio_total) }} {{ factura.moneda }}</dd>
        </div>
        <div>
          <dt>Incoterm</dt>
          <dd>{{ factura.incoterm }}</dd>
        </div>
        <div>
          <dt>Fecha</dt>
          <dd>{{ factura.fecha_factura ?? '—' }}</dd>
        </div>
        <div>
          <dt>Embalaje facturado</dt>
          <dd>{{ formatearMonto(factura.embalaje_en_factura) }}</dd>
        </div>
        <div>
          <dt>Origen preferencial declarado</dt>
          <dd>{{ siNo(factura.origen_preferencial_declarado) }}</dd>
        </div>
        <div v-if="factura.partidas?.length">
          <dt>Partidas</dt>
          <dd>{{ factura.partidas.length }}</dd>
        </div>
      </dl>
    </BaseCard>

    <BaseCard eyebrow="Explicación paso a paso">
      <details class="traza">
        <summary>Ver las {{ resultado.traza.length }} reglas aplicadas, en orden</summary>
        <ol>
          <li v-for="paso in resultado.traza" :key="paso.orden">
            <p class="traza__titulo">
              <span class="traza__regla">{{ paso.regla }}</span>
              {{ paso.nombre }}
              <span class="traza__capa">{{ CAPAS[paso.modulo] }}</span>
            </p>
            <p>{{ paso.explicacion }}</p>
            <p class="traza__fundamento">Fundamento: {{ paso.fundamento }}</p>
          </li>
        </ol>
      </details>
    </BaseCard>

    <p class="resumen__version">Base de conocimiento v{{ resultado.version_base }}</p>
  </div>
</template>

<style scoped>
.resumen {
  display: flex;
  flex-direction: column;
  gap: var(--espacio-4);
}

.metodo {
  display: flex;
  flex-direction: column;
}

.metodo__numero {
  font-family: var(--fuente-titulos);
  font-size: 2rem;
  font-weight: 700;
  color: var(--color-bosque);
}

.metodo__nombre {
  font-size: 1.125rem;
  color: var(--color-esmeralda);
}

.resumen__aviso {
  margin-top: var(--espacio-3);
  color: var(--color-texto-suave);
  font-size: 0.875rem;
}

.valor {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
  gap: var(--espacio-4);
  margin: 0 0 var(--espacio-4);
}

.valor dt {
  font-size: 0.8125rem;
  color: var(--color-texto-suave);
}

.valor dd {
  margin: 0;
  font-family: var(--fuente-titulos);
  font-size: 1.25rem;
  font-weight: 600;
}

.valor__mxn dd {
  color: var(--color-bosque);
  font-size: 1.5rem;
}

table {
  width: 100%;
  border-collapse: collapse;
  font-size: 0.875rem;
}

caption {
  margin-bottom: var(--espacio-2);
  text-align: left;
  font-weight: 600;
}

th,
td {
  padding: var(--espacio-2) 0;
  border-top: 1px solid var(--color-borde);
}

th {
  font-weight: 400;
  text-align: left;
}

td {
  text-align: right;
  white-space: nowrap;
}

.lista {
  display: flex;
  flex-direction: column;
  gap: var(--espacio-3);
  margin: 0;
  padding-left: var(--espacio-4);
}

.lista small {
  display: block;
  color: var(--color-texto-suave);
}

.datos {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(160px, 1fr));
  gap: var(--espacio-4);
  margin: 0;
}

.datos dt {
  font-size: 0.8125rem;
  color: var(--color-texto-suave);
}

.datos dd {
  margin: 0;
  font-weight: 600;
}

.traza summary {
  cursor: pointer;
  font-weight: 600;
  color: var(--color-esmeralda);
}

.traza ol {
  display: flex;
  flex-direction: column;
  gap: var(--espacio-4);
  margin: var(--espacio-4) 0 0;
  padding-left: var(--espacio-6);
  font-size: 0.875rem;
}

.traza__titulo {
  font-weight: 600;
}

.traza__regla {
  margin-right: var(--espacio-2);
  padding: 0 var(--espacio-2);
  border-radius: 6px;
  background: var(--color-menta-suave);
  font-family: var(--fuente-titulos);
  font-size: 0.75rem;
  color: var(--color-bosque);
}

.traza__capa {
  margin-left: var(--espacio-2);
  font-size: 0.75rem;
  font-weight: 400;
  letter-spacing: 0.08em;
  text-transform: uppercase;
  color: var(--color-texto-suave);
}

.traza__fundamento {
  color: var(--color-texto-suave);
}

.resumen__version {
  font-size: 0.75rem;
  color: var(--color-texto-suave);
}
</style>
