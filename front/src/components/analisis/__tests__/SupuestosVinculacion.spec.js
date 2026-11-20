import { describe, expect, it } from 'vitest'
import { mount } from '@vue/test-utils'

import SupuestosVinculacion from '../SupuestosVinculacion.vue'

const pregunta = {
  hecho: 'vinculacion_supuestos',
  tipo: 'lista',
  dominio: [1, 2, 3, 4, 5, 6, 7, 8],
  texto: '¿Se cumple alguno de los supuestos de vinculación del art. 68?',
}

const montar = (props = {}) => mount(SupuestosVinculacion, { props: { pregunta, ...props } })
const casillas = (wrapper) => wrapper.findAll('input[type="checkbox"]')
const continuar = (wrapper) => wrapper.find('button[type="submit"]')

describe('SupuestosVinculacion', () => {
  it('lista las ocho fracciones del art. 68 y "Ninguno"', () => {
    const wrapper = montar()
    const filas = wrapper.findAll('.supuesto')
    expect(filas).toHaveLength(9)
    expect(filas[0].text()).toContain('I.')
    expect(filas[7].text()).toContain('VIII.')
    expect(filas[7].text()).toContain('Son de la misma familia.')
    expect(filas[8].text()).toBe('Ninguno')
    expect(wrapper.find('[role="status"]').text()).toBe(
      'Marque los supuestos que se cumplen o elija Ninguno.',
    )
    expect(continuar(wrapper).attributes('disabled')).toBeDefined()
  })

  it('envía los supuestos marcados en orden', async () => {
    const wrapper = montar()
    await casillas(wrapper)[4].setValue(true)
    await casillas(wrapper)[0].setValue(true)
    expect(wrapper.find('[role="status"]').text()).toBe(
      '2 supuestos marcados. Se preguntará si influyó en el precio.',
    )

    await wrapper.find('form').trigger('submit')
    expect(wrapper.emitted('responder')[0]).toEqual([[1, 5]])
  })

  it('"Ninguno" desmarca los demás y se envía como lista vacía', async () => {
    const wrapper = montar()
    await casillas(wrapper)[2].setValue(true)
    await casillas(wrapper)[8].setValue(true)

    expect(wrapper.findAll('.supuesto--marcado')).toHaveLength(1)
    expect(wrapper.find('[role="status"]').text()).toBe('Comprador y vendedor no están vinculados.')
    await wrapper.find('form').trigger('submit')
    expect(wrapper.emitted('responder')[0]).toEqual([[]])

    await casillas(wrapper)[3].setValue(true)
    expect(wrapper.find('.supuesto--ninguno').classes()).not.toContain('supuesto--marcado')
  })

  it('al corregir marca la respuesta anterior', () => {
    expect(montar({ valor: [4] }).findAll('.supuesto--marcado')).toHaveLength(1)
    expect(montar({ valor: [] }).find('.supuesto--ninguno').classes()).toContain(
      'supuesto--marcado',
    )
  })
})
