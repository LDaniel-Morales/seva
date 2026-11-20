<script setup>
import HistorialGeneral from '@/components/historial/HistorialGeneral.vue'
import MisValoraciones from '@/components/historial/MisValoraciones.vue'
import { useSesionStore } from '@/stores/sesion'

// Una sola ruta (/historial): el admin ve el historial general y el agente, sus valoraciones.
const sesion = useSesionStore()
</script>

<template>
  <HistorialGeneral v-if="sesion.esAdmin" />
  <MisValoraciones v-else />
</template>
