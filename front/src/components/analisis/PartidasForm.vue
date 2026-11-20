<script setup>
import { computed } from 'vue'

import BaseButton from '@/components/BaseButton.vue'
import { formatearMonto, mismoMonto } from '@/utils/montos'
import { filaVacia, importeDe, sumaPartidas } from '@/utils/partidas'

// Tabla editable de las partidas de la factura. No bloquea: si la suma no coincide con el
// precio pagado solo lo avisa (puede haber cargos fuera de las partidas).
const props = defineProps({
  moneda: { type: String, default: '' },
  precioTotal: { type: String, default: null },
  errores: { type: Object, default: () => ({}) },
})

const filas = defineModel({ type: Array, required: true })

const suma = computed(() => sumaPartidas(filas.value))
const difiere = computed(
  () =>
    suma.value !== null && props.precioTotal !== null && !mismoMonto(suma.value, props.precioTotal),
)

function agregar() {
  filas.value = [...filas.value, filaVacia()]
}

function quitar(indice) {
  filas.value = filas.value.filter((_, i) => i !== indice)
}

// Se edita la fila en su lugar: reemplazar el arreglo perdería cambios hechos en el mismo
// ciclo (el modelo no se actualiza hasta que el padre vuelve a renderizar).
function actualizar(indice, campo, valor) {
  filas.value[indice][campo] = valor
}

const errorDe = (indice, campo) => props.errores[indice]?.[campo] ?? ''
const sugerido = (fila) => {
  const importe = importeDe(fila)
  return importe === null ? '' : formatearMonto(importe)
}
</script>

<template>
  <fieldset class="partidas">
    <legend class="partidas__titulo">Partidas</legend>

    <table v-if="filas.length" class="partidas__tabla">
      <thead>
        <tr>
          <th scope="col">Descripción</th>
          <th scope="col" class="numero">Cantidad</th>
          <th scope="col" class="numero">Precio unitario</th>
          <th scope="col" class="numero">Importe</th>
          <th scope="col">Origen</th>
          <th scope="col"><span class="solo-lectores">Acciones</span></th>
        </tr>
      </thead>
      <tbody>
        <tr v-for="(fila, i) in filas" :key="i">
          <td>
            <input
              :value="fila.descripcion"
              :aria-label="`Descripción de la partida ${i + 1}`"
              :aria-invalid="!!errorDe(i, 'descripcion') || undefined"
              :title="errorDe(i, 'descripcion') || undefined"
              @input="actualizar(i, 'descripcion', $event.target.value)"
            />
          </td>
          <td v-for="campo in ['cantidad', 'precio_unitario']" :key="campo">
            <input
              :value="fila[campo]"
              class="mono numero"
              inputmode="decimal"
              :aria-label="`${campo === 'cantidad' ? 'Cantidad' : 'Precio unitario'} de la partida ${i + 1}`"
              :aria-invalid="!!errorDe(i, campo) || undefined"
              :title="errorDe(i, campo) || undefined"
              @input="actualizar(i, campo, $event.target.value)"
            />
          </td>
          <td>
            <input
              :value="fila.importe"
              class="mono numero"
              inputmode="decimal"
              :placeholder="sugerido(fila)"
              :aria-label="`Importe de la partida ${i + 1}`"
              :aria-invalid="!!errorDe(i, 'importe') || undefined"
              :title="errorDe(i, 'importe') || undefined"
              @input="actualizar(i, 'importe', $event.target.value)"
            />
          </td>
          <td>
            <input
              :value="fila.origen"
              class="partidas__origen"
              :aria-label="`País de origen de la partida ${i + 1}`"
              @input="actualizar(i, 'origen', $event.target.value)"
            />
          </td>
          <td>
            <button type="button" class="partidas__quitar" @click="quitar(i)">
              Quitar<span class="solo-lectores"> la partida {{ i + 1 }}</span>
            </button>
          </td>
        </tr>
      </tbody>
      <tfoot v-if="suma !== null">
        <tr>
          <th scope="row" colspan="3">Suma de las partidas</th>
          <td class="mono numero partidas__suma">{{ formatearMonto(suma) }} {{ moneda }}</td>
          <td colspan="2" />
        </tr>
      </tfoot>
    </table>

    <ul v-if="Object.keys(errores).length" class="partidas__errores" role="alert">
      <template v-for="(e, i) in errores" :key="i">
        <li v-for="(mensaje, campo) in e" :key="campo">
          Partida {{ Number(i) + 1 }}: {{ mensaje }}
        </li>
      </template>
    </ul>

    <p v-if="difiere" class="partidas__aviso" role="status">
      La suma de las partidas no coincide con el precio pagado ({{ formatearMonto(precioTotal) }}
      {{ moneda }}). Revise si hay cargos fuera de las partidas.
    </p>

    <div>
      <BaseButton variante="secundario" @click="agregar">Agregar partida</BaseButton>
    </div>
  </fieldset>
</template>

<style scoped>
.partidas {
  display: grid;
  gap: 14px;
  min-width: 0;
  margin: 0;
  padding: 0;
  border: 0;
}

.partidas__titulo {
  margin-bottom: 4px;
  padding: 0;
  color: var(--fg-1);
  font: var(--weight-semibold) 14px var(--font-body);
}

.partidas__tabla {
  width: 100%;
  border-collapse: collapse;
  font-size: 14px;
}

.partidas__tabla th {
  padding: 0 8px 8px 0;
  color: var(--fg-2);
  font: var(--weight-medium) 13px var(--font-body);
  text-align: left;
}

.partidas__tabla td {
  padding: 0 8px 8px 0;
}

.partidas__tabla th.numero {
  text-align: right;
}

.partidas__tabla input {
  width: 100%;
  height: 38px;
  padding: 0 10px;
  border: 1px solid var(--border-2);
  border-radius: var(--radius-sm);
  background: var(--bg-surface);
  color: var(--fg-1);
  font-size: 14px;
  outline: none;
}

.partidas__tabla input.numero {
  text-align: right;
}

.partidas__tabla input:focus {
  border-color: var(--seva-emerald-600);
  box-shadow: 0 0 0 3px rgb(5 150 105 / 0.2);
}

.partidas__tabla input[aria-invalid='true'] {
  border-color: var(--seva-error-icon);
}

.partidas__tabla input::placeholder {
  color: var(--fg-3);
}

.partidas__tabla tbody td:nth-child(1) {
  width: 36%;
}

.partidas__origen {
  max-width: 96px;
}

.partidas__quitar {
  height: 38px;
  padding: 0 4px;
  border: 0;
  background: transparent;
  color: var(--fg-2);
  font: var(--weight-medium) 13px var(--font-body);
  cursor: pointer;
}

.partidas__quitar:hover {
  color: var(--fg-1);
  text-decoration: underline;
}

.partidas__tabla tfoot th {
  padding-top: 8px;
  color: var(--fg-2);
  text-align: right;
}

.partidas__suma {
  padding: 8px 10px 0 0;
  color: var(--fg-1);
  font-weight: var(--weight-semibold);
  text-align: right;
}

.partidas__errores {
  margin: 0;
  padding-left: 18px;
  color: var(--seva-error-icon);
  font-size: 13px;
}

.partidas__aviso {
  color: var(--fg-2);
  font-size: 13px;
}
</style>
