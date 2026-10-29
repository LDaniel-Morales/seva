import { beforeEach, describe, expect, it } from 'vitest'
import { flushPromises, mount } from '@vue/test-utils'
import { createPinia, setActivePinia } from 'pinia'
import { createMemoryHistory, createRouter } from 'vue-router'

import { guardaDeSesion, routes } from '../router'
import { useSesionStore } from '../stores/sesion'
import App from '../App.vue'

async function montarEn(ruta) {
  const router = createRouter({ history: createMemoryHistory(), routes })
  router.beforeEach(guardaDeSesion)
  router.push(ruta)
  await router.isReady()
  return { wrapper: mount(App, { global: { plugins: [router] } }), router }
}

function iniciarSesion() {
  const sesion = useSesionStore()
  sesion.token = 'tkn'
  sesion.usuario = { nombre: 'Ana Pérez', rol: 'aduanero' }
  return sesion
}

describe('App', () => {
  beforeEach(() => {
    localStorage.clear()
    setActivePinia(createPinia())
  })

  it('muestra el inicio dentro del layout cuando hay sesión', async () => {
    iniciarSesion()

    const { wrapper } = await montarEn('/')

    expect(wrapper.find('.sidebar').exists()).toBe(true)
    expect(wrapper.find('.cuenta').text()).toContain('Ana Pérez')
    expect(wrapper.text()).toContain('Sistema Experto de Valoración Aduanera')
  })

  it('muestra el login sin layout cuando no hay sesión', async () => {
    const { wrapper, router } = await montarEn('/')

    expect(router.currentRoute.value.name).toBe('login')
    expect(wrapper.find('.sidebar').exists()).toBe(false)
    expect(wrapper.find('form').exists()).toBe(true)
  })

  it('cierra la sesión desde la barra lateral', async () => {
    const sesion = iniciarSesion()
    const { wrapper, router } = await montarEn('/')

    await wrapper.find('.cuenta__salir').trigger('click')
    await flushPromises()

    expect(sesion.autenticado).toBe(false)
    expect(router.currentRoute.value.name).toBe('login')
  })
})
