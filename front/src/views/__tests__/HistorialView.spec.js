import { beforeEach, describe, expect, it, vi } from 'vitest'
import { flushPromises, mount } from '@vue/test-utils'
import { createPinia, setActivePinia } from 'pinia'
import { createMemoryHistory, createRouter } from 'vue-router'

import * as apiAnalisis from '@/api/analisis'
import * as apiUsuarios from '@/api/usuarios'
import { campo } from '@/__tests__/ayudantes'
import { routes } from '@/router'
import { useSesionStore } from '@/stores/sesion'
import HistorialView from '../HistorialView.vue'

vi.mock('@/api/analisis')
vi.mock('@/api/usuarios')

function fila(id, estado, extra = {}) {
  return {
    id,
    usuario_id: 1,
    usuario_nombre: 'Ana',
    estado,
    metodo_sugerido: estado === 'completo' ? 1 : null,
    valor_aduana_mxn: estado === 'completo' ? '127491.000000' : null,
    precio_total: '4821.00',
    moneda: 'EUR',
    incoterm: 'EXW',
    version_base: '0.1.1',
    creado_en: '2026-10-29T08:00:00Z',
    actualizado_en: '2026-10-29T08:00:00Z',
    ...extra,
  }
}

function pagina(elementos, extra = {}) {
  return { elementos, total: elementos.length, pagina: 1, tamano: 20, ...extra }
}

async function montar(ruta = '/historial', rol = 'aduanero') {
  const sesion = useSesionStore()
  sesion.token = 'tkn'
  sesion.usuario = { nombre: 'Ana', rol }
  const router = createRouter({ history: createMemoryHistory(), routes })
  router.push(ruta)
  await router.isReady()
  const wrapper = mount(HistorialView, { global: { plugins: [router] } })
  await flushPromises()
  return { wrapper, router }
}

describe('HistorialView', () => {
  beforeEach(() => {
    localStorage.clear()
    vi.resetAllMocks()
    setActivePinia(createPinia())
    apiUsuarios.listarUsuarios.mockResolvedValue([{ id: 3, nombre: 'Luis' }])
  })

  it('lista los análisis con su estado, factura y valor', async () => {
    apiAnalisis.listarAnalisis.mockResolvedValue(pagina([fila(2, 'completo'), fila(1, 'borrador')]))

    const { wrapper } = await montar()

    const filas = wrapper.findAll('tbody tr')
    expect(filas).toHaveLength(2)
    expect(filas[0].text()).toContain('Concluida')
    expect(filas[0].text()).toContain('4,821.00 EUR · EXW')
    expect(filas[0].text()).toContain('127,491.00')
    expect(filas[0].find('a').text()).toBe('Ver')
    expect(filas[1].find('a').text()).toBe('Continuar')
    expect(filas[1].find('a').attributes('href')).toBe('/analisis/1')
    expect(wrapper.text()).not.toContain('Usuario')
  })

  it('aplica los filtros de la URL al consultar', async () => {
    apiAnalisis.listarAnalisis.mockResolvedValue(pagina([]))

    await montar('/historial?estado=borrador&metodo=4&pagina=2')

    expect(apiAnalisis.listarAnalisis).toHaveBeenCalledWith(
      expect.objectContaining({ estado: 'borrador', metodo: '4', pagina: '2', tamano: 20 }),
    )
  })

  it('al filtrar actualiza la URL y vuelve a consultar', async () => {
    apiAnalisis.listarAnalisis.mockResolvedValue(pagina([]))
    const { wrapper, router } = await montar()

    await campo(wrapper, 'Estado').setValue('completo')
    await wrapper.find('form').trigger('submit')
    await flushPromises()

    expect(router.currentRoute.value.query).toEqual({ estado: 'completo' })
    expect(apiAnalisis.listarAnalisis).toHaveBeenLastCalledWith(
      expect.objectContaining({ estado: 'completo' }),
    )
  })

  it('pagina el resultado', async () => {
    apiAnalisis.listarAnalisis.mockResolvedValue(pagina([fila(1, 'completo')], { total: 45 }))
    const { wrapper, router } = await montar()

    expect(wrapper.text()).toContain('Página 1 de 3')
    await wrapper
      .findAll('button')
      .find((b) => b.text() === 'Siguiente')
      .trigger('click')
    await flushPromises()

    expect(router.currentRoute.value.query.pagina).toBe('2')
  })

  it('el admin ve la columna y el filtro de usuario', async () => {
    apiAnalisis.listarAnalisis.mockResolvedValue(pagina([fila(1, 'completo')]))

    const { wrapper } = await montar('/historial', 'admin')

    expect(apiUsuarios.listarUsuarios).toHaveBeenCalled()
    expect(campo(wrapper, 'Usuario').text()).toContain('Luis')
    expect(wrapper.find('thead').text()).toContain('Usuario')
  })

  it('avisa cuando no hay resultados', async () => {
    apiAnalisis.listarAnalisis.mockResolvedValue(pagina([]))

    const { wrapper } = await montar()

    expect(wrapper.text()).toContain('No hay valoraciones con estos filtros.')
  })
})
