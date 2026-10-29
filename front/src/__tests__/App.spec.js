import { describe, it, expect } from 'vitest'
import { mount } from '@vue/test-utils'
import { createRouter, createMemoryHistory } from 'vue-router'

import App from '../App.vue'
import { routes } from '../router'

async function montarEn(ruta, rutasExtra = []) {
  const router = createRouter({
    history: createMemoryHistory(),
    routes: [...routes, ...rutasExtra],
  })
  router.push(ruta)
  await router.isReady()
  return mount(App, { global: { plugins: [router] } })
}

describe('App', () => {
  it('muestra la vista de inicio dentro del layout principal', async () => {
    const wrapper = await montarEn('/')

    expect(wrapper.find('.sidebar').exists()).toBe(true)
    expect(wrapper.text()).toContain('Sistema Experto de Valoración Aduanera')
  })

  it('omite el layout en rutas con meta.sinLayout', async () => {
    const publica = {
      path: '/publica',
      component: { template: '<p>Vista pública</p>' },
      meta: { sinLayout: true },
    }

    const wrapper = await montarEn('/publica', [publica])

    expect(wrapper.find('.sidebar').exists()).toBe(false)
    expect(wrapper.text()).toContain('Vista pública')
  })
})
