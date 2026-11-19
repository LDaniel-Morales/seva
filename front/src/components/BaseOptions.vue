<script setup>
import { computed, useId } from 'vue'

// Grupo de opciones: "radio" elige una; "checkbox" elige varias (el modelo es una lista).
const props = defineProps({
  etiqueta: { type: String, required: true },
  opciones: { type: Array, required: true },
  tipo: { type: String, default: 'radio', validator: (v) => ['radio', 'checkbox'].includes(v) },
  ayuda: { type: String, default: '' },
  error: { type: String, default: '' },
  enLinea: { type: Boolean, default: false },
})

const modelo = defineModel({ type: [String, Number, Boolean, Array], default: null })
const id = useId()

const descritaPor = computed(() =>
  [props.ayuda && `${id}-ayuda`, props.error && `${id}-error`].filter(Boolean).join(' '),
)

function marcada(valor) {
  return props.tipo === 'checkbox' ? (modelo.value ?? []).includes(valor) : modelo.value === valor
}

function cambiar(valor, activa) {
  if (props.tipo === 'radio') {
    modelo.value = valor
    return
  }
  const actuales = modelo.value ?? []
  modelo.value = activa ? [...actuales, valor] : actuales.filter((v) => v !== valor)
}
</script>

<template>
  <fieldset
    class="opciones"
    :class="{ 'opciones--error': error }"
    :aria-describedby="descritaPor || undefined"
  >
    <legend class="opciones__etiqueta">{{ etiqueta }}</legend>
    <div class="opciones__lista" :class="{ 'opciones__lista--en-linea': enLinea }">
      <label v-for="opcion in opciones" :key="String(opcion.valor)" class="opcion">
        <input
          :type="tipo"
          :name="id"
          :checked="marcada(opcion.valor)"
          @change="cambiar(opcion.valor, $event.target.checked)"
        />
        <span>{{ opcion.texto }}</span>
      </label>
    </div>
    <p v-if="ayuda" :id="`${id}-ayuda`" class="opciones__ayuda">{{ ayuda }}</p>
    <p v-if="error" :id="`${id}-error`" class="opciones__error">{{ error }}</p>
  </fieldset>
</template>

<style scoped>
.opciones {
  display: flex;
  flex-direction: column;
  gap: var(--espacio-2);
  margin: 0;
  padding: 0;
  border: 0;
  min-width: 0;
}

.opciones__etiqueta {
  margin-bottom: var(--espacio-2);
  padding: 0;
  font: var(--weight-medium) 14px/1.4 var(--font-body);
  color: var(--fg-1);
}

.opciones__lista {
  display: flex;
  flex-direction: column;
  gap: var(--espacio-2);
}

.opciones__lista--en-linea {
  flex-direction: row;
  flex-wrap: wrap;
  gap: var(--espacio-3);
}

.opcion {
  display: flex;
  align-items: flex-start;
  gap: var(--espacio-2);
  padding: var(--espacio-2) var(--espacio-3);
  border: 1px solid var(--border-2);
  border-radius: var(--radius-sm);
  background: var(--bg-surface);
  cursor: pointer;
  transition:
    background var(--dur-fast) var(--ease-standard),
    border-color var(--dur-fast) var(--ease-standard);
}

.opcion:has(input:checked) {
  border-color: var(--color-esmeralda);
  background: var(--color-menta-suave);
}

.opcion input {
  margin-top: 0.25rem;
  accent-color: var(--color-esmeralda);
}

.opciones__ayuda,
.opciones__error {
  font-size: 0.8125rem;
}

.opciones__ayuda {
  color: var(--color-texto-suave);
}

.opciones__error {
  color: var(--seva-error-fg);
}

.opciones--error .opcion {
  border-color: var(--color-error);
}
</style>
