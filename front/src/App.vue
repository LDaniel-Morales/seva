<script setup>
import { RouterView, useRoute } from 'vue-router'

import AppLayout from '@/components/AppLayout.vue'
import BaseToast from '@/components/BaseToast.vue'

// Las rutas con meta.sinLayout (p. ej. el login) se muestran sin la barra lateral.
const route = useRoute()
</script>

<template>
  <RouterView v-if="route.meta.sinLayout" />
  <AppLayout v-else>
    <RouterView />
  </AppLayout>
  <BaseToast />
</template>
