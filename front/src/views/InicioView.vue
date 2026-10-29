<script setup>
import BaseCard from '@/components/BaseCard.vue'
import EyebrowLabel from '@/components/EyebrowLabel.vue'
</script>

<template>
  <section class="inicio">
    <header>
      <EyebrowLabel>Inicio</EyebrowLabel>
      <h1>Sistema Experto de Valoración Aduanera</h1>
    </header>
    <BaseCard eyebrow="Capa 1 • Aplicabilidad" titulo="¿Qué método de valoración aplica?">
      <p>
        SEVA sugiere el método de valoración aduanera aplicable a una importación y, cuando procede
        el valor de transacción, calcula el valor en aduana con su fundamento legal.
      </p>
    </BaseCard>
  </section>
</template>

<style scoped>
.inicio {
  display: flex;
  flex-direction: column;
  gap: var(--espacio-6);
  max-width: 960px;
}
</style>
