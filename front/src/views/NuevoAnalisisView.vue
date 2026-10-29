<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'

import { crearAnalisis } from '@/api/analisis'
import BaseCard from '@/components/BaseCard.vue'
import EyebrowLabel from '@/components/EyebrowLabel.vue'
import FacturaForm from '@/components/analisis/FacturaForm.vue'
import PasosAnalisis from '@/components/analisis/PasosAnalisis.vue'

const router = useRouter()
const enviando = ref(false)
const error = ref('')

async function crear({ factura, respuestas }) {
  error.value = ''
  enviando.value = true
  try {
    const analisis = await crearAnalisis(factura, respuestas)
    await router.push({ name: 'analisis', params: { id: analisis.id } })
  } catch (e) {
    error.value = e.message
  } finally {
    enviando.value = false
  }
}
</script>

<template>
  <section class="vista">
    <header class="vista__encabezado">
      <EyebrowLabel>Nuevo análisis</EyebrowLabel>
      <h1>Datos de la factura</h1>
      <PasosAnalisis actual="factura" />
    </header>
    <BaseCard eyebrow="Paso 1 • Factura" titulo="Captura los datos de la factura comercial">
      <p v-if="error" class="vista__error" role="alert">{{ error }}</p>
      <FacturaForm :enviando="enviando" @enviar="crear" />
    </BaseCard>
  </section>
</template>

<style scoped>
.vista {
  display: flex;
  flex-direction: column;
  gap: var(--espacio-6);
  max-width: 1040px;
}

.vista__encabezado {
  display: flex;
  flex-direction: column;
  gap: var(--espacio-3);
}

.vista__error {
  margin-bottom: var(--espacio-4);
  padding: var(--espacio-2) var(--espacio-3);
  border-radius: var(--radio-control);
  background: #fef2f2;
  color: var(--color-error);
  font-size: 0.875rem;
}
</style>
