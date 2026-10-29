import { beforeEach, describe, expect, it, vi } from 'vitest'
import { flushPromises, mount } from '@vue/test-utils'
import { createPinia, setActivePinia } from 'pinia'
import { createMemoryHistory, createRouter } from 'vue-router'

import * as api from '@/api/analisis'
import { ErrorApi } from '@/api/cliente'
import { campo, elegir } from '@/__tests__/ayudantes'
import { routes } from '@/router'
import NuevoAnalisisView from '../NuevoAnalisisView.vue'

vi.mock('@/api/analisis')

async function montarYEnviar() {
  const router = createRouter({ history: createMemoryHistory(), routes })
  router.push('/analisis/nuevo')
  await router.isReady()
  const wrapper = mount(NuevoAnalisisView, { global: { plugins: [router] } })
  await campo(wrapper, 'Total de la factura').setValue('1000')
  await campo(wrapper, 'Moneda').setValue('MXN')
  await campo(wrapper, 'Incoterm').setValue('CIF')
  await campo(wrapper, 'Embalaje ya facturado').setValue('0')
  await elegir(wrapper, '¿La factura incluye una declaración de origen preferencial?', 'No')
  await wrapper.find('form').trigger('submit')
  await flushPromises()
  return { wrapper, router }
}

describe('NuevoAnalisisView', () => {
  beforeEach(() => {
    vi.resetAllMocks()
    setActivePinia(createPinia())
  })

  it('crea el análisis y abre el asistente', async () => {
    api.crearAnalisis.mockResolvedValue({ id: 12 })

    const { router } = await montarYEnviar()

    expect(api.crearAnalisis).toHaveBeenCalledWith(
      {
        precio_total: '1000',
        moneda: 'MXN',
        incoterm: 'CIF',
        embalaje_en_factura: '0',
        origen_preferencial_declarado: false,
      },
      {},
    )
    expect(router.currentRoute.value.fullPath).toBe('/analisis/12')
  })

  it('muestra el error de la API', async () => {
    api.crearAnalisis.mockRejectedValue(new ErrorApi(422, 'Revisa los datos.'))

    const { wrapper, router } = await montarYEnviar()

    expect(wrapper.find('[role="alert"]').text()).toBe('Revisa los datos.')
    expect(router.currentRoute.value.name).toBe('nuevo-analisis')
  })
})
