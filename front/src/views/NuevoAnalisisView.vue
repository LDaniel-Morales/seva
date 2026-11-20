<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'

import { crearAnalisis } from '@/api/analisis'
import BaseAlert from '@/components/BaseAlert.vue'
import DatosOperacionForm from '@/components/analisis/DatosOperacionForm.vue'
import PasosAnalisis from '@/components/analisis/PasosAnalisis.vue'
import { useAvisosStore } from '@/stores/avisos'

// Paso 1. El folio lo asigna la API al guardar; desde ahí se muestra en el encabezado.
const router = useRouter()
const avisos = useAvisosStore()
const enviando = ref(false)
const error = ref('')

async function crear({ borrador, ...datos }) {
  error.value = ''
  enviando.value = true
  try {
    const analisis = await crearAnalisis(datos)
    if (borrador) {
      avisos.mostrar(`Borrador ${analisis.folio} guardado`)
      await router.push({ name: 'historial' })
    } else {
      await router.push({ name: 'continuar-analisis', params: { id: analisis.id } })
    }
  } catch (e) {
    error.value = e.message
  } finally {
    enviando.value = false
  }
}
</script>

<template>
  <section>
    <div class="pagina__encabezado">
      <div class="pagina__titulo">
        <h1>Nueva valoración</h1>
      </div>
    </div>
    <PasosAnalisis actual="factura" />
    <div class="paso">
      <div class="paso__titulo">
        <h2>Datos de la operación</h2>
        <p class="pagina__contexto">
          Capture los datos de la factura comercial. SEVA los usará para el cálculo del valor en
          aduana.
        </p>
      </div>
      <BaseAlert v-if="error" tono="error" :titulo="error" />
      <DatosOperacionForm :enviando="enviando" @enviar="crear" />
    </div>
  </section>
</template>

<style scoped>
.paso {
  display: grid;
  gap: 28px;
}

.paso__titulo {
  display: grid;
  gap: 4px;
}
</style>
