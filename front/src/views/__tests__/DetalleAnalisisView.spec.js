import { beforeEach, describe, expect, it, vi } from 'vitest'
import { flushPromises, mount } from '@vue/test-utils'
import { createPinia, setActivePinia } from 'pinia'
import { createMemoryHistory, createRouter } from 'vue-router'

import * as api from '@/api/analisis'
import * as conocimiento from '@/api/conocimiento'
import { routes } from '@/router'
import { useSesionStore } from '@/stores/sesion'
import DetalleAnalisisView from '../DetalleAnalisisView.vue'

vi.mock('@/api/analisis')
vi.mock('@/api/conocimiento')

function analisis(extra = {}) {
  return {
    id: 7,
    folio: 'SEVA-2026-0007',
    usuario_id: 2,
    estado: 'completo',
    metodo_sugerido: 1,
    valor_aduana_mxn: '127491.000000',
    version_base: '0.1.3',
    creado_en: '2026-10-29T08:00:00Z',
    entrada: {
      operacion: {
        rfc_importador: 'IME140822KQ7',
        fraccion_arancelaria: '8467.19.99',
        descripcion_mercancia: 'Equipo neumático',
        fecha_entrada: '2026-10-13',
      },
      factura: { precio_total: '4821.00', moneda: 'EUR', incoterm: 'EXW', partidas: [{}, {}] },
      respuestas: { hay_compraventa: true, restriccion_existe: false, tipo_cambio: '21.0000' },
    },
    resultado: {
      estado: 'completo',
      metodo_sugerido: 1,
      metodos_descartados: [],
      valor_aduana: {
        moneda: 'EUR',
        moneda_factura: '6071.00',
        tipo_cambio: '21.0000',
        mxn: '127491.000000',
      },
      incrementables: [],
      no_integrables: [],
      notas: [{ texto: 'Origen preferencial', regla: 'C2-NOT-01', fundamento: 'Art. 64 LA' }],
      traza: [
        {
          orden: 1,
          nombre: 'Sin restricciones',
          explicacion: 'El vendedor no impone restricciones.',
          fundamento: 'Art. 67 fr. I LA',
        },
      ],
      preguntas_pendientes: [],
    },
    ...extra,
  }
}

async function montar({ rol = 'aduanero', id = 2 } = {}) {
  const sesion = useSesionStore()
  sesion.token = 'tkn'
  sesion.usuario = { id, nombre: 'Ana', rol }
  const router = createRouter({ history: createMemoryHistory(), routes })
  router.push('/analisis/7')
  await router.isReady()
  const wrapper = mount(DetalleAnalisisView, { global: { plugins: [router] } })
  await flushPromises()
  return wrapper
}

const pestana = async (wrapper, texto) => {
  await wrapper
    .findAll('[role="tab"]')
    .find((t) => t.text() === texto)
    .trigger('click')
  await flushPromises()
}

describe('DetalleAnalisisView', () => {
  beforeEach(() => {
    vi.resetAllMocks()
    setActivePinia(createPinia())
    conocimiento.obtenerPreguntas.mockResolvedValue([
      { hecho: 'hay_compraventa', texto: '¿Hay compraventa?', ayuda: { articulo: 'Art. 64 LA' } },
    ])
  })

  it('muestra folio, estado, método, mercancía y valor', async () => {
    api.obtenerAnalisis.mockResolvedValue(analisis())
    const wrapper = await montar()

    const encabezado = wrapper.find('.encabezado').text()
    expect(encabezado).toContain('SEVA-2026-0007')
    expect(encabezado).toContain('Concluida')
    expect(encabezado).toContain('Método 1, Valor de transacción')
    expect(encabezado).toContain('Equipo neumático')
    expect(encabezado).toContain('$ 127,491.00 MXN')
    expect(encabezado).not.toContain('Solo lectura')
    expect(wrapper.find('.ruta').text()).toContain('Mis valoraciones')
    expect(wrapper.findAll('[role="tab"]').map((t) => t.text())).toEqual([
      'Resumen',
      'Respuestas',
      'Cálculo',
    ])
  })

  it('el resumen tiene los datos de la operación, la explicación y las notas', async () => {
    api.obtenerAnalisis.mockResolvedValue(analisis())
    const wrapper = await montar()

    const datos = wrapper.find('.datos').text()
    expect(datos).toContain('IME140822KQ7')
    expect(datos).toContain('4,821.00 EUR')
    expect(datos).toContain('13/10/2026')
    expect(datos).toContain('21.0000')
    expect(datos).toContain('0.1.3')
    expect(wrapper.text()).toContain('Sin restricciones.')
    expect(wrapper.text()).toContain('Origen preferencial')
  })

  it('las respuestas se ven en solo lectura', async () => {
    api.obtenerAnalisis.mockResolvedValue(analisis())
    const wrapper = await montar()
    await pestana(wrapper, 'Respuestas')

    const filas = wrapper.findAll('.fila')
    expect(filas).toHaveLength(2)
    expect(filas[0].text()).toContain('¿Hay compraventa?')
    expect(wrapper.find('.fila__cambiar').exists()).toBe(false)
  })

  it('el cálculo usa el desglose del resultado', async () => {
    api.obtenerAnalisis.mockResolvedValue(analisis())
    const wrapper = await montar()
    await pestana(wrapper, 'Cálculo')
    expect(wrapper.find('.calculo__fila--total').text()).toContain('127,491.00 MXN')
  })

  it('un borrador propio ofrece continuar; sin método explica que no hay cálculo', async () => {
    api.obtenerAnalisis.mockResolvedValue(
      analisis({
        estado: 'borrador',
        metodo_sugerido: null,
        valor_aduana_mxn: null,
        resultado: { ...analisis().resultado, metodo_sugerido: null, valor_aduana: null },
      }),
    )
    const wrapper = await montar()

    const continuar = wrapper.findAll('a').find((a) => a.text() === 'Continuar valoración')
    expect(continuar.attributes('href')).toBe('/analisis/7/continuar')
    expect(wrapper.find('.encabezado').text()).toContain('Sin cálculo')
    await pestana(wrapper, 'Cálculo')
    expect(wrapper.find('.sin-calculo').text()).toContain('La valoración es un borrador')
  })

  it('el admin ve la valoración de otro en solo lectura y su bitácora', async () => {
    api.obtenerAnalisis.mockResolvedValue(analisis({ estado: 'borrador' }))
    api.obtenerBitacora.mockResolvedValue([
      {
        creado_en: '2026-10-29T08:00:00Z',
        quien: 'Ana',
        que: 'Creó la valoración',
        como: 'Paso 1',
      },
      {
        creado_en: '2026-10-29T08:00:01Z',
        quien: 'SEVA',
        que: 'Determinó el método 1',
        como: 'Motor',
      },
    ])
    const wrapper = await montar({ rol: 'admin', id: 1 })

    expect(wrapper.find('.encabezado').text()).toContain('Solo lectura')
    expect(wrapper.findAll('a').some((a) => a.text() === 'Continuar valoración')).toBe(false)
    expect(wrapper.find('.ruta').text()).toContain('Historial general')

    await pestana(wrapper, 'Bitácora')
    expect(api.obtenerBitacora).toHaveBeenCalledWith(7)
    const filas = wrapper.findAll('tbody tr')
    expect(filas).toHaveLength(2)
    expect(filas[1].text()).toContain('SEVA')
    expect(filas[1].text()).toContain('Determinó el método 1')
  })
})
