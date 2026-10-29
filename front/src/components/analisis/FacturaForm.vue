<script setup>
import { computed, reactive, ref } from 'vue'

import BaseButton from '@/components/BaseButton.vue'
import BaseInput from '@/components/BaseInput.vue'
import BaseOptions from '@/components/BaseOptions.vue'
import BaseSelect from '@/components/BaseSelect.vue'
import { INCOTERMS, MONEDAS } from '@/utils/etiquetas'
import { esPositivo, normalizarMonto } from '@/utils/montos'

// Captura los hechos con fuente "factura" (contrato 1.0) y, si la moneda no es MXN,
// el tipo de cambio que captura el usuario (SP-04).
defineProps({
  enviando: { type: Boolean, default: false },
})
const emit = defineEmits(['enviar'])

const SI_NO = [
  { valor: true, texto: 'Sí' },
  { valor: false, texto: 'No' },
]

const datos = reactive({
  precio_total: '',
  moneda: '',
  incoterm: '',
  fecha_factura: '',
  embalaje_en_factura: '',
  origen_preferencial_declarado: null,
  tipo_cambio: '',
})
const partidas = ref([])
const errores = ref({})

const requiereTipoCambio = computed(() => datos.moneda !== '' && datos.moneda !== 'MXN')

function agregarPartida() {
  partidas.value.push({
    descripcion: '',
    cantidad: '',
    precio_unitario: '',
    importe: '',
    origen: '',
  })
}

function quitarPartida(indice) {
  partidas.value.splice(indice, 1)
}

function validar() {
  const e = {}
  const precio = normalizarMonto(datos.precio_total)
  if (!esPositivo(precio)) e.precio_total = 'Escribe un monto mayor que 0, por ejemplo 4821.00.'
  if (!datos.moneda) e.moneda = 'Elige la moneda de la factura.'
  if (!datos.incoterm) e.incoterm = 'Elige el Incoterm pactado.'
  if (normalizarMonto(datos.embalaje_en_factura) === null) {
    e.embalaje_en_factura = 'Escribe el importe del embalaje facturado, o 0 si no hay.'
  }
  if (datos.origen_preferencial_declarado === null) {
    e.origen_preferencial_declarado = 'Indica si la factura declara origen preferencial.'
  }
  if (requiereTipoCambio.value && !esPositivo(normalizarMonto(datos.tipo_cambio))) {
    e.tipo_cambio = 'Escribe el tipo de cambio a pesos, por ejemplo 21.0000.'
  }
  partidas.value.forEach((partida, indice) => {
    if (!partida.descripcion.trim()) e[`partida-${indice}`] = 'Cada partida necesita descripción.'
    for (const campo of ['cantidad', 'precio_unitario', 'importe']) {
      if (partida[campo].trim() && normalizarMonto(partida[campo]) === null) {
        e[`partida-${indice}`] = 'Revisa los montos de la partida.'
      }
    }
  })
  errores.value = e
  return Object.keys(e).length === 0
}

function construirPartidas() {
  return partidas.value.map((partida) => {
    const resultado = { descripcion: partida.descripcion.trim() }
    for (const campo of ['cantidad', 'precio_unitario', 'importe']) {
      const monto = normalizarMonto(partida[campo])
      if (monto !== null) resultado[campo] = monto
    }
    if (partida.origen.trim()) resultado.origen = partida.origen.trim()
    return resultado
  })
}

function enviar() {
  if (!validar()) return
  const factura = {
    precio_total: normalizarMonto(datos.precio_total),
    moneda: datos.moneda,
    incoterm: datos.incoterm,
    embalaje_en_factura: normalizarMonto(datos.embalaje_en_factura),
    origen_preferencial_declarado: datos.origen_preferencial_declarado,
  }
  if (datos.fecha_factura) factura.fecha_factura = datos.fecha_factura
  if (partidas.value.length) factura.partidas = construirPartidas()
  const respuestas = requiereTipoCambio.value
    ? { tipo_cambio: normalizarMonto(datos.tipo_cambio) }
    : {}
  emit('enviar', { factura, respuestas })
}
</script>

<template>
  <form class="factura" novalidate @submit.prevent="enviar">
    <div class="factura__rejilla">
      <BaseInput
        v-model="datos.precio_total"
        etiqueta="Total de la factura"
        inputmode="decimal"
        placeholder="4821.00"
        :error="errores.precio_total"
      />
      <BaseSelect
        v-model="datos.moneda"
        etiqueta="Moneda"
        :opciones="MONEDAS"
        :error="errores.moneda"
      />
      <BaseSelect
        v-model="datos.incoterm"
        etiqueta="Incoterm"
        :opciones="INCOTERMS"
        ayuda="Define qué gastos de transporte y seguro ya incluye el precio."
        :error="errores.incoterm"
      />
      <BaseInput v-model="datos.fecha_factura" etiqueta="Fecha de la factura" type="date" />
      <BaseInput
        v-model="datos.embalaje_en_factura"
        etiqueta="Embalaje ya facturado"
        inputmode="decimal"
        placeholder="0.00"
        ayuda="Importe del embalaje que viene como partida de la factura; 0 si no hay."
        :error="errores.embalaje_en_factura"
      />
      <BaseInput
        v-if="requiereTipoCambio"
        v-model="datos.tipo_cambio"
        etiqueta="Tipo de cambio a pesos"
        inputmode="decimal"
        placeholder="21.0000"
        ayuda="Lo capturas tú; SEVA no consulta fuentes externas."
        :error="errores.tipo_cambio"
      />
    </div>

    <BaseOptions
      v-model="datos.origen_preferencial_declarado"
      etiqueta="¿La factura incluye una declaración de origen preferencial?"
      :opciones="SI_NO"
      en-linea
      :error="errores.origen_preferencial_declarado"
    />

    <section class="partidas" aria-labelledby="titulo-partidas">
      <div class="partidas__encabezado">
        <h3 id="titulo-partidas">Partidas <small>(opcional)</small></h3>
        <BaseButton variante="secundario" @click="agregarPartida">Agregar partida</BaseButton>
      </div>
      <div v-for="(partida, indice) in partidas" :key="indice" class="partida">
        <BaseInput
          v-model="partida.descripcion"
          etiqueta="Descripción"
          class="partida__descripcion"
        />
        <BaseInput v-model="partida.cantidad" etiqueta="Cantidad" inputmode="decimal" />
        <BaseInput
          v-model="partida.precio_unitario"
          etiqueta="Precio unitario"
          inputmode="decimal"
        />
        <BaseInput v-model="partida.importe" etiqueta="Importe" inputmode="decimal" />
        <BaseInput v-model="partida.origen" etiqueta="Origen" placeholder="IT" />
        <BaseButton
          variante="secundario"
          class="partida__quitar"
          :aria-label="`Quitar partida ${indice + 1}`"
          @click="quitarPartida(indice)"
        >
          Quitar
        </BaseButton>
        <p v-if="errores[`partida-${indice}`]" class="partida__error">
          {{ errores[`partida-${indice}`] }}
        </p>
      </div>
    </section>

    <div class="factura__acciones">
      <BaseButton type="submit" :disabled="enviando">
        {{ enviando ? 'Analizando…' : 'Continuar a la Capa 1' }}
      </BaseButton>
    </div>
  </form>
</template>

<style scoped>
.factura {
  display: flex;
  flex-direction: column;
  gap: var(--espacio-6);
}

.factura__rejilla {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
  gap: var(--espacio-4);
}

.partidas {
  display: flex;
  flex-direction: column;
  gap: var(--espacio-3);
}

.partidas__encabezado {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: var(--espacio-4);
}

.partidas__encabezado h3 {
  font-size: 1rem;
}

.partidas__encabezado small {
  font-family: var(--fuente-cuerpo);
  font-weight: 400;
  color: var(--color-texto-suave);
}

.partida {
  display: grid;
  grid-template-columns: 2fr repeat(3, 1fr) 0.7fr auto;
  align-items: end;
  gap: var(--espacio-3);
  padding: var(--espacio-3);
  border: 1px dashed var(--color-borde);
  border-radius: var(--radio-control);
}

.partida__error {
  grid-column: 1 / -1;
  font-size: 0.8125rem;
  color: var(--color-error);
}

.factura__acciones {
  display: flex;
  justify-content: flex-end;
}

@media (max-width: 900px) {
  .partida {
    grid-template-columns: 1fr 1fr;
  }

  .partida__descripcion {
    grid-column: 1 / -1;
  }
}
</style>
