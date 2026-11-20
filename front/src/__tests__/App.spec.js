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
  return {
    wrapper: mount(App, { attachTo: document.body, global: { plugins: [router] } }),
    router,
  }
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

    expect(wrapper.find('.lateral').exists()).toBe(true)
    expect(wrapper.find('.encabezado').text()).toContain('Sistema Experto de Valoración Aduanera')
    expect(wrapper.find('.cuenta').text()).toContain('Ana Pérez')
    expect(wrapper.find('.cuenta__rol').text()).toBe('Agente de aduana')
    expect(wrapper.text()).toContain('Hola, Ana Pérez')
    wrapper.unmount()
  })

  it('muestra el login sin layout cuando no hay sesión', async () => {
    const { wrapper, router } = await montarEn('/')

    expect(router.currentRoute.value.name).toBe('login')
    expect(wrapper.find('.lateral').exists()).toBe(false)
    expect(wrapper.find('form').exists()).toBe(true)
    wrapper.unmount()
  })

  it('cierra la sesión desde la barra lateral después de confirmar', async () => {
    const sesion = iniciarSesion()
    const { wrapper, router } = await montarEn('/')

    await wrapper.find('.lateral__salir').trigger('click')
    const dialogo = document.body.querySelector('[role="alertdialog"]')
    expect(dialogo.textContent).toContain('¿Desea cerrar sesión?')
    expect(sesion.autenticado).toBe(true)

    dialogo.querySelector('.boton--primario').click()
    await flushPromises()

    expect(sesion.autenticado).toBe(false)
    expect(router.currentRoute.value.name).toBe('login')
    wrapper.unmount()
  })

  it('no cierra la sesión si se cancela la confirmación', async () => {
    const sesion = iniciarSesion()
    const { wrapper } = await montarEn('/')

    await wrapper.find('.lateral__salir').trigger('click')
    document.body.querySelector('[role="alertdialog"] .boton--fantasma').click()
    await flushPromises()

    expect(sesion.autenticado).toBe(true)
    expect(document.body.querySelector('[role="alertdialog"]')).toBeNull()
    wrapper.unmount()
  })

  it('arma el menú según el rol', async () => {
    const sesion = iniciarSesion()
    const { wrapper } = await montarEn('/')
    const menu = () => wrapper.findAll('.lateral__enlace').map((e) => e.text())

    expect(menu()).toEqual([
      'Inicio',
      'Nueva valoración',
      'Mis valoraciones',
      'Marco legal',
      'Base de reglas',
      'Cerrar sesión',
    ])
    expect(wrapper.find('.lateral__seccion').text()).toBe('Consulta')
    expect(wrapper.find('a.saltar').attributes('href')).toBe('#contenido')
    expect(wrapper.find('main#contenido').exists()).toBe(true)

    sesion.usuario = { nombre: 'Admin', rol: 'admin' }
    await flushPromises()
    expect(menu()).toEqual([
      'Inicio',
      'Historial general',
      'Usuarios',
      'Nueva valoración',
      'Marco legal',
      'Base de reglas',
      'Cerrar sesión',
    ])
    wrapper.unmount()
  })

  it('muestra el enlace de usuarios solo al admin', async () => {
    const sesion = iniciarSesion()
    const { wrapper } = await montarEn('/')
    expect(wrapper.find('nav').text()).not.toContain('Usuarios')

    sesion.usuario = { nombre: 'Admin', rol: 'admin' }
    await flushPromises()
    expect(wrapper.find('nav').text()).toContain('Usuarios')
    wrapper.unmount()
  })
})
