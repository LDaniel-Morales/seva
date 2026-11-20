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

  const boton = (wrapper, texto) => wrapper.findAll('button').find((b) => b.text() === texto)

  describe('Mis valoraciones (agente)', () => {
    it('lista folio, fecha, importador, mercancía, método, valor y estado', async () => {
      apiAnalisis.listarAnalisis.mockResolvedValue(
        pagina([
          fila(2, 'completo', {
            folio: 'SEVA-2026-0002',
            rfc_importador: 'IME140822KQ7',
            descripcion_mercancia: 'Equipo neumático',
          }),
          fila(1, 'borrador'),
        ]),
      )
      const { wrapper, router } = await montar()

      expect(wrapper.find('h1').text()).toBe('Mis valoraciones')
      expect(wrapper.text()).toContain('2 valoraciones registradas')
      const filas = wrapper.findAll('tbody tr')
      expect(filas[0].text()).toContain('SEVA-2026-0002')
      expect(filas[0].text()).toContain('29/10/2026')
      expect(filas[0].text()).toContain('IME140822KQ7')
      expect(filas[0].text()).toContain('Equipo neumático')
      expect(filas[0].text()).toContain('Método 1')
      expect(filas[0].text()).toContain('127,491.00')
      expect(filas[0].text()).toContain('Concluida')
      expect(filas[1].text()).toContain('Pendiente')
      expect(filas[1].text()).toContain('Borrador')
      expect(wrapper.find('thead').text()).not.toContain('Agente')

      // Con teclado se entra por el folio, que es un enlace al detalle.
      expect(filas[0].find('a').attributes('href')).toBe('/analisis/2')
      expect(filas[0].attributes('tabindex')).toBeUndefined()

      await filas[1].trigger('click')
      await flushPromises()
      expect(router.currentRoute.value.path).toBe('/analisis/1')
    })

    it('busca por folio, RFC o mercancía y lo guarda en la URL', async () => {
      apiAnalisis.listarAnalisis.mockResolvedValue(pagina([]))
      const { wrapper, router } = await montar()

      const buscar = wrapper.find('input[type="search"]')
      await buscar.setValue('IME14')
      await buscar.trigger('change')
      await flushPromises()

      expect(router.currentRoute.value.query).toEqual({ q: 'IME14' })
      expect(apiAnalisis.listarAnalisis).toHaveBeenLastCalledWith(
        expect.objectContaining({ q: 'IME14', pagina: 1, tamano: 20 }),
      )
      expect(wrapper.text()).toContain('No hay valoraciones que coincidan con la búsqueda')
    })

    it('ofrece crear una valoración', async () => {
      apiAnalisis.listarAnalisis.mockResolvedValue(pagina([]))
      const { wrapper } = await montar()
      const nueva = wrapper.findAll('a').find((a) => a.text() === 'Nueva valoración')
      expect(nueva.attributes('href')).toBe('/analisis/nuevo')
    })

    it('pagina el resultado', async () => {
      apiAnalisis.listarAnalisis.mockResolvedValue(pagina([fila(1, 'completo')], { total: 45 }))
      const { wrapper, router } = await montar()

      expect(wrapper.text()).toContain('Página 1 de 3')
      await boton(wrapper, 'Siguiente').trigger('click')
      await flushPromises()

      expect(router.currentRoute.value.query.pagina).toBe('2')
    })
  })

  describe('Historial general (admin)', () => {
    it('muestra la columna del agente y cuántas valoraciones hay', async () => {
      apiAnalisis.listarAnalisis.mockResolvedValue(pagina([fila(1, 'completo')], { total: 30 }))
      const { wrapper } = await montar('/historial', 'admin')

      expect(wrapper.find('h1').text()).toBe('Historial general')
      expect(wrapper.find('thead').text()).toContain('Agente')
      expect(wrapper.find('tbody tr').text()).toContain('Ana')
      expect(wrapper.text()).toContain('Mostrando 1 de 30 valoraciones')
      expect(campo(wrapper, 'Agente').text()).toContain('Luis')
    })

    it('aplica los filtros de la URL al consultar', async () => {
      apiAnalisis.listarAnalisis.mockResolvedValue(pagina([]))

      await montar('/historial?estado=borrador&metodo=pendiente&usuario_id=3&pagina=2', 'admin')

      expect(apiAnalisis.listarAnalisis).toHaveBeenCalledWith(
        expect.objectContaining({
          estado: 'borrador',
          metodo: 'pendiente',
          usuario_id: '3',
          pagina: '2',
          tamano: 20,
        }),
      )
    })

    it('al cambiar un filtro actualiza la URL y vuelve a consultar', async () => {
      apiAnalisis.listarAnalisis.mockResolvedValue(pagina([]))
      const { wrapper, router } = await montar('/historial', 'admin')

      const estado = campo(wrapper, 'Estado')
      await estado.setValue('completo')
      await estado.trigger('change')
      await flushPromises()

      expect(router.currentRoute.value.query).toEqual({ estado: 'completo' })
      expect(apiAnalisis.listarAnalisis).toHaveBeenLastCalledWith(
        expect.objectContaining({ estado: 'completo' }),
      )
    })

    it('sin resultados ofrece limpiar los filtros', async () => {
      apiAnalisis.listarAnalisis.mockResolvedValue(pagina([]))
      const { wrapper, router } = await montar('/historial?metodo=6', 'admin')

      expect(wrapper.text()).toContain('No hay valoraciones con estos filtros')
      await boton(wrapper, 'Limpiar filtros').trigger('click')
      await flushPromises()
      expect(router.currentRoute.value.query).toEqual({})
    })
  })
})
