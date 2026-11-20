import { beforeEach, describe, expect, it, vi } from 'vitest'
import { flushPromises, mount } from '@vue/test-utils'
import { createMemoryHistory, createRouter } from 'vue-router'

import * as conocimiento from '@/api/conocimiento'
import { routes } from '@/router'
import BaseReglasView from '../BaseReglasView.vue'

vi.mock('@/api/conocimiento')

const regla = (id, nombre, modulo = 'C1') => ({
  id,
  nombre,
  modulo,
  fundamento: '',
  explicacion: '',
})

async function montar() {
  const router = createRouter({ history: createMemoryHistory(), routes })
  const wrapper = mount(BaseReglasView, { global: { plugins: [router] } })
  await flushPromises()
  return wrapper
}

const abrir = async (wrapper, texto) => {
  await wrapper
    .findAll('[role="tab"]')
    .find((t) => t.text() === texto)
    .trigger('click')
}

describe('BaseReglasView', () => {
  beforeEach(() => {
    vi.resetAllMocks()
    conocimiento.obtenerPreguntas.mockResolvedValue([
      {
        hecho: 'hay_compraventa',
        texto: '¿La mercancía fue comprada por el importador?',
        ayuda: { simple: 'Debe existir una venta.', articulo: 'Art. 64 LA' },
        reglas: [regla('C1-F0-01', 'Sin compraventa'), regla('C1-FIN-01', 'Método 1 aplicable')],
      },
      {
        hecho: 'restriccion_existe',
        texto: '¿El vendedor limita el uso?',
        ayuda: { simple: 'Restricciones.', articulo: 'Art. 67 fr. I LA' },
        reglas: [regla('C1-F1-00', 'Sin restricciones')],
      },
      {
        hecho: 'restriccion_tipo',
        texto: '¿De qué tipo?',
        ayuda: null,
        reglas: [
          regla('C1-F1-00', 'Sin restricciones'),
          regla('C1-F1-01', 'Restricción no permitida'),
        ],
      },
      {
        hecho: 'hay_identicas_aceptadas',
        texto: '¿Hay mercancías idénticas con valor aceptado?',
        ayuda: null,
        reglas: [],
      },
    ])
  })

  it('explica las dos capas y el orden de los seis métodos con su artículo', async () => {
    const wrapper = await montar()
    expect(wrapper.text()).toContain('Aplicabilidad')
    expect(wrapper.text()).toContain('Cálculo')
    const metodos = wrapper.findAll('.metodos li')
    expect(metodos).toHaveLength(6)
    expect(metodos[1].text()).toContain('Valor de transacción de mercancías idénticas')
    expect(metodos[1].find('a').attributes('href')).toBe('/marco-legal?art=72')
  })

  it('lista los filtros del método 1 con su pregunta, fundamento y reglas de la API', async () => {
    const wrapper = await montar()
    await abrir(wrapper, 'Método 1')

    const filas = wrapper.findAll('tbody tr')
    expect(filas).toHaveLength(6)
    expect(filas[0].text()).toContain('¿La mercancía fue comprada por el importador?')
    expect(filas[0].text()).toContain('C1-F0-01 Sin compraventa')
    expect(filas[0].text()).not.toContain('C1-FIN-01')
    // F1 reúne las reglas de sus dos preguntas sin repetir.
    expect(filas[1].findAll('.reglas li')).toHaveLength(2)
    expect(filas[1].find('a').attributes('href')).toBe('/marco-legal?art=67')
  })

  it('describe la cascada y la inversión entre 4 y 5', async () => {
    const wrapper = await montar()
    await abrir(wrapper, 'Métodos 2 a 6')

    expect(wrapper.text()).toContain('¿Hay mercancías idénticas con valor aceptado?')
    expect(wrapper.findAll('.cascada li')).toHaveLength(5)
    expect(wrapper.text()).toContain('el método 5 puede aplicarse antes que el 4')
  })

  it('muestra la fórmula y la tabla de Incoterms con el grupo D como CIF', async () => {
    const wrapper = await montar()
    await abrir(wrapper, 'Cálculo')

    expect(wrapper.find('.formula').text()).toContain('Valor en aduana =')
    const filas = wrapper.findAll('tbody tr')
    expect(filas).toHaveLength(5)
    expect(filas[4].text()).toContain('DAP, DPU, DDP')
    expect(filas[4].text()).toContain('se trata como CIF')
  })
})
