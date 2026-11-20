<script setup>
import { computed, reactive, ref } from 'vue'

import BaseButton from '@/components/BaseButton.vue'
import BaseCurrencyInput from '@/components/BaseCurrencyInput.vue'
import BaseInput from '@/components/BaseInput.vue'
import BaseOptions from '@/components/BaseOptions.vue'
import BaseSelect from '@/components/BaseSelect.vue'
import { INCOTERMS } from '@/utils/etiquetas'
import { resumenIncoterm } from '@/utils/incoterms'
import { esPositivo, normalizarMonto } from '@/utils/montos'
import { aFila, prepararPartidas } from '@/utils/partidas'
import PartidasForm from './PartidasForm.vue'

// Paso 1 del asistente (contrato 1.1): datos de la operación, hechos de la factura y el tipo
// de cambio, que captura el usuario (SP-04) y viaja como respuesta.
const props = defineProps({
  enviando: { type: Boolean, default: false },
  // Datos que ya traía la valoración (p. ej. de FacturIA): { operacion, factura }.
  inicial: { type: Object, default: null },
})
const emit = defineEmits(['enviar'])

const MONEDAS = ['USD', 'EUR', 'MXN', 'otra']
const RFC = /^[A-ZÑ&]{3,4}\d{6}[A-Z0-9]{3}$/
const FRACCION = /^\d{4}\.\d{2}\.\d{2}( ?\d{2})?$/
const SI_NO = [
  { valor: true, texto: 'Sí' },
  { valor: false, texto: 'No' },
]

const operacionInicial = props.inicial?.operacion ?? {}
const facturaInicial = props.inicial?.factura ?? {}
const datos = reactive({
  rfc: operacionInicial.rfc_importador ?? '',
  fraccion: operacionInicial.fraccion_arancelaria ?? '',
  mercancia: operacionInicial.descripcion_mercancia ?? '',
  precio: facturaInicial.precio_total ?? '',
  moneda: facturaInicial.moneda ?? 'USD',
  incoterm: facturaInicial.incoterm ?? '',
  fecha_entrada: operacionInicial.fecha_entrada ?? '',
  tipo_cambio: '',
  fecha_factura: facturaInicial.fecha_factura ?? '',
  embalaje: facturaInicial.embalaje_en_factura ?? '0',
  origen_preferencial: facturaInicial.origen_preferencial_declarado ?? null,
})
const filasPartidas = ref((facturaInicial.partidas ?? []).map(aFila))
const errores = ref({})
const erroresPartidas = ref({})

const requiereTipoCambio = computed(() => datos.moneda !== 'MXN')
const ayudaIncoterm = computed(() => resumenIncoterm(datos.incoterm))

function validar() {
  const e = {}
  if (!RFC.test(datos.rfc.trim().toUpperCase())) {
    e.rfc = 'Ingrese un RFC válido de 12 o 13 caracteres.'
  }
  if (!FRACCION.test(datos.fraccion.trim())) {
    e.fraccion = 'Ingrese 8 dígitos (0000.00.00) y, en su caso, el NICO.'
  }
  if (!datos.mercancia.trim()) e.mercancia = 'Describa la mercancía.'
  if (!esPositivo(normalizarMonto(datos.precio))) e.precio = 'Ingrese un precio mayor a cero.'
  if (!datos.incoterm) e.incoterm = 'Elija el Incoterm pactado.'
  if (requiereTipoCambio.value && !esPositivo(normalizarMonto(datos.tipo_cambio))) {
    e.tipo_cambio = 'Ingrese el tipo de cambio publicado en el DOF.'
  }
  if (normalizarMonto(datos.embalaje) === null) {
    e.embalaje = 'Ingrese el importe del embalaje facturado, o 0 si no hay.'
  }
  if (datos.origen_preferencial === null) {
    e.origen_preferencial = 'Indique si la factura declara origen preferencial.'
  }
  errores.value = e
  const { errores: deLasPartidas } = prepararPartidas(filasPartidas.value)
  erroresPartidas.value = deLasPartidas
  return Object.keys(e).length === 0 && Object.keys(deLasPartidas).length === 0
}

function enviar(borrador) {
  if (!validar()) return
  const operacion = {
    rfc_importador: datos.rfc.trim().toUpperCase(),
    fraccion_arancelaria: datos.fraccion.trim(),
    descripcion_mercancia: datos.mercancia.trim(),
  }
  if (datos.fecha_entrada) operacion.fecha_entrada = datos.fecha_entrada
  const factura = {
    precio_total: normalizarMonto(datos.precio),
    moneda: datos.moneda,
    incoterm: datos.incoterm,
    embalaje_en_factura: normalizarMonto(datos.embalaje),
    origen_preferencial_declarado: datos.origen_preferencial,
  }
  if (datos.fecha_factura) factura.fecha_factura = datos.fecha_factura
  const { partidas } = prepararPartidas(filasPartidas.value)
  if (partidas.length) factura.partidas = partidas
  const respuestas = requiereTipoCambio.value
    ? { tipo_cambio: normalizarMonto(datos.tipo_cambio) }
    : {}
  emit('enviar', { operacion, factura, respuestas, borrador })
}
</script>

<template>
  <form class="operacion" novalidate @submit.prevent="enviar(false)">
    <div class="operacion__rejilla">
      <BaseInput
        v-model="datos.rfc"
        etiqueta="RFC del importador"
        mono
        class="operacion__rfc"
        ayuda="12 o 13 caracteres"
        :error="errores.rfc"
      />
      <BaseInput
        v-model="datos.fraccion"
        etiqueta="Fracción arancelaria"
        mono
        ayuda="8 dígitos más NICO"
        :error="errores.fraccion"
      />
      <BaseInput
        v-model="datos.mercancia"
        etiqueta="Descripción de la mercancía"
        class="operacion__ancha"
        :error="errores.mercancia"
      />
      <BaseCurrencyInput
        v-model="datos.precio"
        v-model:moneda="datos.moneda"
        etiqueta="Precio pagado"
        :monedas="MONEDAS"
        ayuda="Importe total de la factura"
        :error="errores.precio"
      />
      <BaseSelect
        v-model="datos.incoterm"
        etiqueta="Incoterm"
        :opciones="INCOTERMS"
        :ayuda="ayudaIncoterm"
        :error="errores.incoterm"
      />
      <BaseInput v-model="datos.fecha_entrada" etiqueta="Fecha de entrada" type="date" />
      <BaseInput
        v-if="requiereTipoCambio"
        v-model="datos.tipo_cambio"
        etiqueta="Tipo de cambio (DOF)"
        mono
        inputmode="decimal"
        ayuda="Publicado el día hábil anterior"
        :error="errores.tipo_cambio"
      />
      <BaseInput v-model="datos.fecha_factura" etiqueta="Fecha de la factura" type="date" />
      <BaseInput
        v-model="datos.embalaje"
        etiqueta="Embalaje ya facturado"
        mono
        inputmode="decimal"
        ayuda="Embalaje incluido como partida de la factura; 0 si no hay"
        :error="errores.embalaje"
      />
      <BaseOptions
        v-model="datos.origen_preferencial"
        class="operacion__ancha"
        etiqueta="¿La factura incluye una declaración de origen preferencial?"
        :opciones="SI_NO"
        en-linea
        :error="errores.origen_preferencial"
      />
      <PartidasForm
        v-model="filasPartidas"
        class="operacion__ancha"
        :moneda="datos.moneda"
        :precio-total="normalizarMonto(datos.precio)"
        :errores="erroresPartidas"
      />
    </div>
    <div class="operacion__acciones">
      <BaseButton variante="fantasma" :disabled="enviando" @click="enviar(true)">
        Guardar borrador
      </BaseButton>
      <BaseButton type="submit" :disabled="enviando">
        {{ enviando ? 'Guardando…' : 'Continuar' }}
      </BaseButton>
    </div>
  </form>
</template>

<style scoped>
.operacion {
  display: grid;
  gap: 28px;
}

.operacion__rejilla {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 24px 28px;
  padding: var(--space-8);
  border: 1px solid var(--border-1);
  border-radius: var(--radius-lg);
  background: var(--bg-surface);
}

.operacion__ancha {
  grid-column: 1 / -1;
}

.operacion__rfc :deep(input) {
  text-transform: uppercase;
}

.operacion__acciones {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: var(--space-3);
}

@media (max-width: 900px) {
  .operacion__rejilla {
    grid-template-columns: 1fr;
  }
}
</style>
