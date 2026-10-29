import { describe, expect, it } from 'vitest'
import { mount } from '@vue/test-utils'

import PasosAnalisis from '../PasosAnalisis.vue'

function estados(wrapper) {
  return wrapper.findAll('li').map((li) => li.classes().find((c) => c.startsWith('paso--')))
}

describe('PasosAnalisis', () => {
  it('marca los pasos hechos, el actual y los pendientes', () => {
    const wrapper = mount(PasosAnalisis, { props: { actual: 'C1' } })

    expect(estados(wrapper)).toEqual([
      'paso--hecho',
      'paso--actual',
      'paso--pendiente',
      'paso--pendiente',
      'paso--pendiente',
    ])
    expect(wrapper.find('[aria-current="step"]').text()).toContain('Capa 1')
  })

  it('omite la cascada cuando aplica el método 1', () => {
    const wrapper = mount(PasosAnalisis, { props: { actual: 'C2', cascada: false } })

    expect(estados(wrapper)[2]).toBe('paso--omitido')
    expect(estados(wrapper)[3]).toBe('paso--actual')
  })

  it('omite la Capa 2 cuando se descarta el método 1', () => {
    const wrapper = mount(PasosAnalisis, { props: { actual: 'resultado', cascada: true } })

    expect(estados(wrapper)).toEqual([
      'paso--hecho',
      'paso--hecho',
      'paso--hecho',
      'paso--omitido',
      'paso--actual',
    ])
  })
})
