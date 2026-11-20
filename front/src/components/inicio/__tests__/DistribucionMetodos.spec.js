import { describe, expect, it } from 'vitest'
import { mount } from '@vue/test-utils'

import DistribucionMetodos from '../DistribucionMetodos.vue'

function porMetodo(totales) {
  return totales.map((total, indice) => ({ metodo: indice + 1, total }))
}

describe('DistribucionMetodos', () => {
  it('escribe el número y el porcentaje de cada método', () => {
    const wrapper = mount(DistribucionMetodos, {
      props: { porMetodo: porMetodo([3, 1, 0, 0, 0, 0]) },
    })

    const filas = wrapper.findAll('tbody tr')
    expect(filas).toHaveLength(6)
    expect(filas[0].text()).toContain('Valor de transacción')
    expect(filas[0].find('.distribucion__valor').text()).toBe('3 (75 %)')
    expect(filas[1].find('.distribucion__valor').text()).toBe('1 (25 %)')
  })

  it('escala las barras contra el método más frecuente', () => {
    const wrapper = mount(DistribucionMetodos, {
      props: { porMetodo: porMetodo([4, 2, 0, 0, 0, 0]) },
    })

    const barras = wrapper.findAll('.distribucion__barra')
    expect(barras.map((b) => b.attributes('style'))).toEqual(['width: 100%;', 'width: 50%;'])
  })

  it('avisa cuando aún no hay análisis completos', () => {
    const wrapper = mount(DistribucionMetodos, {
      props: { porMetodo: porMetodo([0, 0, 0, 0, 0, 0]) },
    })

    expect(wrapper.text()).toBe('Aún no hay valoraciones concluidas.')
  })
})
