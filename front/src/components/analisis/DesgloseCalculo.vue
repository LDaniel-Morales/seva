<script setup>
import { computed, ref } from 'vue'

import CitaLey from '@/components/CitaLey.vue'
import { METODOS, citaCorta } from '@/utils/etiquetas'
import { formatearMonto, sumarMontos } from '@/utils/montos'

// Desglose del valor en aduana (resultado y detalle): precio, incrementables plegados, no
// integrables, subtotal, tipo de cambio y total. Sin valor, explica por qué no hay cálculo.
const props = defineProps({
  resultado: { type: Object, required: true },
  factura: { type: Object, default: null },
  // Para imprimir: incrementables siempre desglosados y sin botón para plegarlos.
  fijo: { type: Boolean, default: false },
})

const metodo = computed(() => props.resultado.metodo_sugerido)
const valor = computed(() => props.resultado.valor_aduana)
const motivoSinCalculo = computed(() =>
  metodo.value
    ? `Se aplicó el método ${metodo.value}, ${METODOS[metodo.value]}. SEVA sugiere el método y no calcula el valor en este caso.`
    : 'La valoración es un borrador. El cálculo se realiza cuando SEVA determina el método 1.',
)
// Los incrementables se muestran como una sola fila con su suma; se despliegan al pedirlo.
const verIncrementables = ref(props.fijo)
const notaSinCalculo = computed(() =>
  metodo.value === 6 ? props.resultado.notas.find((n) => n.regla?.startsWith('CM-M6')) : null,
)

const filasCalculo = computed(() => {
  if (!valor.value) return []
  const filas = []
  if (props.factura) {
    filas.push({
      signo: '',
      concepto: 'Precio pagado',
      cita: 'Art. 64 LA',
      importe: `${formatearMonto(props.factura.precio_total)} ${valor.value.moneda}`,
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
</script>

<template>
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
          v-if="fila.plegable && !fijo"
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
      <span class="mono calculo__importe" role="cell"> {{ formatearMonto(valor.mxn) }} MXN </span>
    </div>
  </div>
  <div v-else class="sin-calculo">
    <p class="sin-calculo__titulo">Sin cálculo</p>
    <p>{{ motivoSinCalculo }}</p>
    <p v-if="notaSinCalculo">{{ notaSinCalculo.texto }}</p>
  </div>
</template>

<style scoped>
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
  gap: 8px;
  max-width: 640px;
  padding: 14px 0;
  color: var(--fg-2);
}

.sin-calculo__titulo {
  color: var(--fg-1);
  font-weight: var(--weight-semibold);
}
</style>
