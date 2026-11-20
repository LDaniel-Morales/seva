import { describe, expect, it } from 'vitest'
import { mount } from '@vue/test-utils'

import PasosAnalisis from '../PasosAnalisis.vue'

function estados(wrapper) {
  return wrapper.findAll('li').map((li) => li.classes().find((c) => c.startsWith('paso--')))
}

describe('PasosAnalisis', () => {
  it('muestra los tres pasos del prototipo', () => {
    const wrapper = mount(PasosAnalisis, { props: { actual: 'factura' } })

    expect(wrapper.findAll('.paso__texto').map((t) => t.text())).toEqual([
      'Datos de la operación',
      'Aplicabilidad',
      'Resultado',
    ])
    expect(estados(wrapper)).toEqual(['paso--actual', 'paso--pendiente', 'paso--pendiente'])
  })

  it.each(['C1', 'CM', 'C2'])('la capa %s es el paso de aplicabilidad', (capa) => {
    const wrapper = mount(PasosAnalisis, { props: { actual: capa } })

    expect(estados(wrapper)).toEqual(['paso--hecho', 'paso--actual', 'paso--pendiente'])
    expect(wrapper.find('[aria-current="step"]').text()).toContain('Aplicabilidad')
  })

  it('en el resultado marca los dos primeros como hechos', () => {
    const wrapper = mount(PasosAnalisis, { props: { actual: 'resultado' } })

    expect(estados(wrapper)).toEqual(['paso--hecho', 'paso--hecho', 'paso--actual'])
  })
})
