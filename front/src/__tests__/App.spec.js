import { beforeEach, describe, expect, it, vi } from 'vitest'
import { flushPromises, mount } from '@vue/test-utils'
import { createPinia, setActivePinia } from 'pinia'
import { createMemoryHistory, createRouter } from 'vue-router'

import { guardaDeSesion, routes } from '../router'
import { useSesionStore } from '../stores/sesion'
import App from '../App.vue'
import * as estadisticas from '../api/estadisticas'

vi.mock('../api/estadisticas')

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
    estadisticas.obtenerResumen.mockResolvedValue({
      total: 0,
      borradores: 0,
      completos: 0,
      por_metodo: [],
      ultimos: [],
    })
    estadisticas.obtenerVersionBase.mockResolvedValue(null)
  })

  it('muestra el inicio dentro del layout cuando hay sesión', async () => {
    iniciarSesion()

    const { wrapper } = await montarEn('/')

    expect(wrapper.find('.sidebar').exists()).toBe(true)
    expect(wrapper.find('.cuenta').text()).toContain('Ana Pérez')
    expect(wrapper.text()).toContain('Hola, Ana Pérez')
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

  it('muestra el enlace de usuarios solo al admin', async () => {
    const sesion = iniciarSesion()
    const { wrapper } = await montarEn('/')
    expect(wrapper.find('nav').text()).not.toContain('Usuarios')

    sesion.usuario = { nombre: 'Admin', rol: 'admin' }
    await flushPromises()
    expect(wrapper.find('nav').text()).toContain('Usuarios')
  })
})
