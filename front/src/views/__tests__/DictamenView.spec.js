import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'
import { flushPromises, mount } from '@vue/test-utils'
import { createPinia, setActivePinia } from 'pinia'
import { createMemoryHistory, createRouter } from 'vue-router'

import * as api from '@/api/analisis'
import * as conocimiento from '@/api/conocimiento'
import { routes } from '@/router'
import DictamenView from '../DictamenView.vue'

vi.mock('@/api/analisis')
vi.mock('@/api/conocimiento')

const ANALISIS = {
  id: 7,
  folio: 'SEVA-2026-0007',
  usuario_id: 2,
  estado: 'completo',
  metodo_sugerido: 1,
  valor_aduana_mxn: '127491.000000',
  version_base: '0.1.3',
  creado_en: '2026-10-29T08:00:00Z',
  actualizado_en: '2026-10-29T09:00:00Z',
  entrada: {
    operacion: { rfc_importador: 'IME140822KQ7', descripcion_mercancia: 'Equipo neumático' },
    factura: { precio_total: '4821.00', moneda: 'EUR', incoterm: 'EXW' },
    respuestas: { hay_compraventa: true },
  },
  resultado: {
    metodo_sugerido: 1,
    metodos_descartados: [],
    valor_aduana: {
      moneda: 'EUR',
      moneda_factura: '4846.00',
      tipo_cambio: '21.0000',
      mxn: '127491.000000',
    },
    incrementables: [{ descripcion: 'Seguro', monto: '25.00', fundamento: 'Art. 65 fr. I d) LA' }],
    no_integrables: [],
    notas: [{ texto: 'Origen preferencial declarado.', fundamento: 'Art. 64 LA' }],
    traza: [
      {
        orden: 1,
        nombre: 'Hay compraventa',
        explicacion: 'Existe una venta para exportación.',
        fundamento: 'Art. 64 LA',
      },
    ],
  },
}

async function montar(ruta = '/analisis/7/dictamen') {
  const router = createRouter({ history: createMemoryHistory(), routes })
  router.push(ruta)
  await router.isReady()
  const wrapper = mount(DictamenView, { global: { plugins: [router] } })
  await flushPromises()
  return wrapper
}

describe('DictamenView', () => {
  const titulo = document.title

  beforeEach(() => {
    vi.resetAllMocks()
    setActivePinia(createPinia())
    api.obtenerAnalisis.mockResolvedValue(ANALISIS)
    conocimiento.obtenerPreguntas.mockResolvedValue([])
    window.print = vi.fn()
  })

  afterEach(() => (document.title = titulo))

  it('reúne folio, método, valor, datos, explicación, desglose, notas y versión de la base', async () => {
    const wrapper = await montar()
    const texto = wrapper.text()

    expect(texto).toContain('SEVA-2026-0007')
    expect(texto).toContain('Método 1, Valor de transacción')
    expect(texto).toContain('$ 127,491.00 MXN')
    expect(texto).toContain('IME140822KQ7')
    expect(texto).toContain('Hay compraventa.')
    expect(texto).toContain('Origen preferencial declarado.')
    expect(texto).toContain('0.1.3')
    // El desglose se imprime con los incrementables abiertos y sin botón.
    expect(wrapper.find('.calculo__fila--detalle').text()).toContain('Seguro')
    expect(wrapper.find('.calculo__plegar').exists()).toBe(false)
    expect(window.print).not.toHaveBeenCalled()
  })

  it('usa el folio como nombre del archivo y abre el diálogo con ?imprimir=1', async () => {
    const wrapper = await montar('/analisis/7/dictamen?imprimir=1')

    expect(document.title).toBe('SEVA-2026-0007')
    expect(window.print).toHaveBeenCalledTimes(1)
    wrapper.unmount()
    expect(document.title).toBe(titulo)
  })
})
