import { beforeEach, describe, expect, it, vi } from 'vitest'
import { flushPromises, mount } from '@vue/test-utils'
import { createPinia, setActivePinia } from 'pinia'
import { createMemoryHistory, createRouter } from 'vue-router'

import * as api from '@/api/analisis'
import { ErrorApi } from '@/api/cliente'
import { campo, elegir } from '@/__tests__/ayudantes'
import { routes } from '@/router'
import { useAvisosStore } from '@/stores/avisos'
import NuevoAnalisisView from '../NuevoAnalisisView.vue'

vi.mock('@/api/analisis')

async function montarYLlenar() {
  const router = createRouter({ history: createMemoryHistory(), routes })
  router.push('/analisis/nuevo')
  await router.isReady()
  const wrapper = mount(NuevoAnalisisView, { global: { plugins: [router] } })
  await campo(wrapper, 'RFC del importador').setValue('IMP260115AB3')
  await campo(wrapper, 'Fracción arancelaria').setValue('8471.30.01')
  await campo(wrapper, 'Descripción de la mercancía').setValue('Computadoras portátiles')
  await campo(wrapper, 'Precio pagado').setValue('1000')
  await wrapper.find('select[aria-label="Moneda de precio pagado"]').setValue('MXN')
  await campo(wrapper, 'Incoterm').setValue('CIF')
  await elegir(wrapper, '¿La factura incluye una declaración de origen preferencial?', 'No')
  return { wrapper, router }
}

describe('NuevoAnalisisView', () => {
  beforeEach(() => {
    vi.resetAllMocks()
    setActivePinia(createPinia())
  })

  it('muestra el paso 1 del asistente', async () => {
    const { wrapper } = await montarYLlenar()

    expect(wrapper.find('h1').text()).toBe('Nueva valoración')
    expect(wrapper.find('[aria-current="step"]').text()).toContain('Datos de la operación')
  })

  it('crea la valoración con el contrato 1.1 y abre el asistente', async () => {
    api.crearAnalisis.mockResolvedValue({ id: 12, folio: 'SEVA-2026-0012' })
    const { wrapper, router } = await montarYLlenar()

    await wrapper.find('form').trigger('submit')
    await flushPromises()

    expect(api.crearAnalisis).toHaveBeenCalledWith({
      operacion: {
        rfc_importador: 'IMP260115AB3',
        fraccion_arancelaria: '8471.30.01',
        descripcion_mercancia: 'Computadoras portátiles',
      },
      factura: {
        precio_total: '1000',
        moneda: 'MXN',
        incoterm: 'CIF',
        embalaje_en_factura: '0',
        origen_preferencial_declarado: false,
      },
      respuestas: {},
    })
    expect(router.currentRoute.value.fullPath).toBe('/analisis/12/continuar')
  })

  it('guarda un borrador y regresa a las valoraciones con un aviso', async () => {
    api.crearAnalisis.mockResolvedValue({ id: 12, folio: 'SEVA-2026-0012' })
    const { wrapper, router } = await montarYLlenar()

    await wrapper
      .findAll('button')
      .find((b) => b.text() === 'Guardar borrador')
      .trigger('click')
    await flushPromises()

    expect(router.currentRoute.value.name).toBe('historial')
    expect(useAvisosStore().texto).toBe('Borrador SEVA-2026-0012 guardado')
  })

  it('muestra el error de la API', async () => {
    api.crearAnalisis.mockRejectedValue(new ErrorApi(422, 'Revisa los datos.'))
    const { wrapper, router } = await montarYLlenar()

    await wrapper.find('form').trigger('submit')
    await flushPromises()

    expect(wrapper.find('[role="alert"]').text()).toBe('Revisa los datos.')
    expect(router.currentRoute.value.name).toBe('nuevo-analisis')
  })
})
