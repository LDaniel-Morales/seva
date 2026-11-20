import { beforeEach, describe, expect, it, vi } from 'vitest'
import { flushPromises, mount } from '@vue/test-utils'
import { createPinia, setActivePinia } from 'pinia'
import { createMemoryHistory, createRouter } from 'vue-router'

import * as auth from '@/api/auth'
import { ErrorApi } from '@/api/cliente'
import { routes } from '@/router'
import LoginView from '../LoginView.vue'

vi.mock('@/api/auth')

async function montar(ruta = '/login') {
  const historial = { path: '/historial', name: 'historial', component: { render: () => null } }
  const router = createRouter({ history: createMemoryHistory(), routes: [historial, ...routes] })
  router.push(ruta)
  await router.isReady()
  const wrapper = mount(LoginView, { global: { plugins: [router] } })
  return { wrapper, router }
}

async function enviar(wrapper) {
  const [correo, contrasena] = wrapper.findAll('input')
  await correo.setValue('ana@seva.mx')
  await contrasena.setValue('secreta-123')
  await wrapper.find('form').trigger('submit')
  await flushPromises()
}

describe('LoginView', () => {
  beforeEach(() => {
    localStorage.clear()
    vi.resetAllMocks()
    setActivePinia(createPinia())
  })

  it('inicia sesión y lleva al inicio', async () => {
    auth.iniciarSesion.mockResolvedValue({ access_token: 'tkn', usuario: { rol: 'aduanero' } })
    const { wrapper, router } = await montar()

    await enviar(wrapper)

    expect(auth.iniciarSesion).toHaveBeenCalledWith('ana@seva.mx', 'secreta-123')
    expect(router.currentRoute.value.name).toBe('inicio')
  })

  it('lleva al admin al historial general', async () => {
    auth.iniciarSesion.mockResolvedValue({ access_token: 'tkn', usuario: { rol: 'admin' } })
    const { wrapper, router } = await montar()

    await enviar(wrapper)

    expect(router.currentRoute.value.name).toBe('historial')
  })

  it('regresa a la ruta que se pidió antes del login', async () => {
    auth.iniciarSesion.mockResolvedValue({ access_token: 'tkn', usuario: { rol: 'aduanero' } })
    const { wrapper, router } = await montar('/login?redirect=/historial?pagina=2')

    await enviar(wrapper)

    expect(router.currentRoute.value.fullPath).toBe('/historial?pagina=2')
  })

  it('ignora un redirect hacia otro sitio', async () => {
    auth.iniciarSesion.mockResolvedValue({ access_token: 'tkn', usuario: { rol: 'aduanero' } })
    const { wrapper, router } = await montar('/login?redirect=//sitio-externo.com')

    await enviar(wrapper)

    expect(router.currentRoute.value.name).toBe('inicio')
  })

  it('muestra el error de la API', async () => {
    auth.iniciarSesion.mockRejectedValue(new ErrorApi(401, 'Correo o contraseña incorrectos.'))
    const { wrapper, router } = await montar()

    await enviar(wrapper)

    expect(wrapper.find('[role="alert"]').text()).toBe('Correo o contraseña incorrectos.')
    expect(router.currentRoute.value.name).toBe('login')
    expect(wrapper.find('button[type="submit"]').attributes('disabled')).toBeUndefined()
  })

  it('muestra y oculta la contraseña', async () => {
    const { wrapper } = await montar()
    const contrasena = wrapper.findAll('input')[1]
    const boton = wrapper.find('.login__ver')

    expect(contrasena.attributes('type')).toBe('password')
    await boton.trigger('click')
    expect(contrasena.attributes('type')).toBe('text')
    expect(boton.text()).toBe('Ocultar')
    expect(boton.attributes('aria-label')).toBe('Ocultar contraseña')
  })

  it('no ofrece accesos de demostración', async () => {
    const { wrapper } = await montar()

    expect(wrapper.text()).not.toContain('demostración')
    expect(wrapper.find('img').attributes('alt')).toBe('SEVA')
  })
})
