import '@phosphor-icons/web/light'
import '@phosphor-icons/web/bold'
import './assets/styles/base.css'

import { createApp } from 'vue'
import { createPinia } from 'pinia'

import App from './App.vue'
import { configurarCliente } from './api/cliente'
import router from './router'
import { useSesionStore } from './stores/sesion'

const app = createApp(App)

app.use(createPinia())
app.use(router)

const sesion = useSesionStore()
configurarCliente({
  token: () => sesion.token,
  noAutorizado: () => {
    sesion.cerrarSesion()
    router.push({ name: 'login', query: { redirect: router.currentRoute.value.fullPath } })
  },
})

// Antes de montar se confirma que la sesión guardada sigue vigente.
sesion.verificarSesion().finally(() => app.mount('#app'))
