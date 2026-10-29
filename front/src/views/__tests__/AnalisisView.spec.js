import { beforeEach, describe, expect, it, vi } from 'vitest'
import { flushPromises, mount } from '@vue/test-utils'
import { createPinia, setActivePinia } from 'pinia'
import { createMemoryHistory, createRouter } from 'vue-router'

import * as api from '@/api/analisis'
import { ErrorApi } from '@/api/cliente'
import { elegir } from '@/__tests__/ayudantes'
import { routes } from '@/router'
import AnalisisView from '../AnalisisView.vue'

vi.mock('@/api/analisis')

function pregunta(hecho, capa, tipo = 'bool') {
  return {
    hecho,
    texto: `¿${hecho}?`,
    tipo,
    capa,
    dominio: null,
    fuente: 'usuario',
    fundamento: 'Art. 64 LA',
  }
}

function analisis({ estado = 'borrador', preguntas = [], ...resultado } = {}) {
  return {
    id: 7,
    estado,
    entrada: { factura: { incoterm: 'EXW' }, respuestas: {} },
    resultado: {
      metodo_sugerido: null,
      metodos_descartados: [],
      valor_aduana: null,
      incrementables: [],
      no_integrables: [],
      notas: [],
      traza: [],
      preguntas_pendientes: preguntas,
      version_base: '0.1.1',
      ...resultado,
    },
  }
}

async function montar() {
  const router = createRouter({ history: createMemoryHistory(), routes })
  router.push('/analisis/7')
  await router.isReady()
  const wrapper = mount(AnalisisView, { global: { plugins: [router] } })
  await flushPromises()
  return wrapper
}

describe('AnalisisView', () => {
  beforeEach(() => {
    vi.resetAllMocks()
    setActivePinia(createPinia())
  })

  it('muestra las preguntas de la Capa 1 de un borrador', async () => {
    api.obtenerAnalisis.mockResolvedValue(
      analisis({ preguntas: [pregunta('hay_compraventa', 'C1')] }),
    )

    const wrapper = await montar()

    expect(api.obtenerAnalisis).toHaveBeenCalledWith('7')
    expect(wrapper.text()).toContain('¿Se puede usar el precio de la factura?')
    expect(wrapper.text()).toContain('Capa 1 • Aplicabilidad')
    expect(wrapper.text()).toContain('¿hay_compraventa?')
  })

  it('envía las respuestas y muestra el resultado al completar', async () => {
    api.obtenerAnalisis.mockResolvedValue(
      analisis({ preguntas: [pregunta('hay_compraventa', 'C1')] }),
    )
    api.responderAnalisis.mockResolvedValue(
      analisis({
        estado: 'completo',
        metodo_sugerido: 1,
        valor_aduana: {
          moneda: 'EUR',
          moneda_factura: '6071.00',
          tipo_cambio: '21.0000',
          mxn: '127491.000000',
        },
        notas: [{ texto: 'Origen preferencial', regla: 'C2-NOT-01', fundamento: 'Arts. 64 a 66' }],
      }),
    )
    const wrapper = await montar()

    await elegir(wrapper, '¿hay_compraventa?', 'Sí')
    await wrapper.find('form').trigger('submit')
    await flushPromises()

    expect(api.responderAnalisis).toHaveBeenCalledWith(7, { hay_compraventa: true })
    expect(wrapper.text()).toContain('Resultado del análisis')
    expect(wrapper.text()).toContain('Método 1')
    expect(wrapper.text()).toContain('Valor de transacción')
    expect(wrapper.text()).toContain('$ 127,491.00')
    expect(wrapper.text()).toContain('Origen preferencial')
  })

  it('en la cascada explica por qué se descartó el método 1', async () => {
    api.obtenerAnalisis.mockResolvedValue(
      analisis({
        preguntas: [pregunta('hay_identicas_aceptadas', 'CM')],
        metodos_descartados: [
          { metodo: 1, regla: 'C1-F0-01', motivo: 'No hubo compraventa.', fundamento: 'Art. 64' },
        ],
      }),
    )

    const wrapper = await montar()

    expect(wrapper.text()).toContain('Se descartó el valor de transacción.')
    expect(wrapper.text()).toContain('No hubo compraventa.')
    expect(wrapper.find('.paso--omitido').text()).toContain('Capa 2')
  })

  it('en la Capa 2 muestra la ayuda del Incoterm', async () => {
    api.obtenerAnalisis.mockResolvedValue(
      analisis({ metodo_sugerido: 1, preguntas: [pregunta('seguro', 'C2', 'decimal')] }),
    )

    const wrapper = await montar()

    expect(wrapper.text()).toContain('Incoterm EXW')
    expect(wrapper.text()).toContain('Calcular valor en aduana')
  })

  it('muestra el error de la API sin perder el borrador', async () => {
    api.obtenerAnalisis.mockResolvedValue(
      analisis({ preguntas: [pregunta('hay_compraventa', 'C1')] }),
    )
    api.responderAnalisis.mockRejectedValue(new ErrorApi(422, 'Revisa los datos.'))
    const wrapper = await montar()

    await elegir(wrapper, '¿hay_compraventa?', 'No')
    await wrapper.find('form').trigger('submit')
    await flushPromises()

    expect(wrapper.find('[role="alert"]').text()).toBe('Revisa los datos.')
    expect(wrapper.text()).toContain('¿hay_compraventa?')
  })

  it('informa si el análisis no existe', async () => {
    api.obtenerAnalisis.mockRejectedValue(new ErrorApi(404, 'El análisis no existe.'))

    const wrapper = await montar()

    expect(wrapper.find('[role="alert"]').text()).toBe('El análisis no existe.')
  })
})
