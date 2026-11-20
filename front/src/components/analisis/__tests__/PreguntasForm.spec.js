import { describe, expect, it } from 'vitest'
import { mount } from '@vue/test-utils'

import { campo, elegir, grupo } from '@/__tests__/ayudantes'
import PreguntasForm from '../PreguntasForm.vue'

function pregunta(hecho, tipo, texto, dominio = null) {
  return { hecho, tipo, texto, dominio, capa: 'C1', fuente: 'usuario', fundamento: 'Art. 64 LA' }
}

const PREGUNTAS = [
  pregunta('hay_compraventa', 'bool', '¿Hay compraventa?'),
  pregunta('restriccion_tipo', 'enum', '¿De qué tipo es la restricción?', [
    'ley',
    'zona',
    'no_sustancial',
    'otra',
  ]),
  pregunta('vinculacion_supuestos', 'lista', '¿Hay vinculación?', [1, 2, 3, 4, 5, 6, 7, 8]),
  pregunta('seguro', 'decimal', 'Seguro de transporte'),
]

describe('PreguntasForm', () => {
  it('pinta cada pregunta según su tipo, con su fundamento', () => {
    const wrapper = mount(PreguntasForm, { props: { preguntas: PREGUNTAS } })

    expect(grupo(wrapper, '¿Hay compraventa?').findAll('input[type="radio"]')).toHaveLength(2)
    expect(grupo(wrapper, '¿De qué tipo es la restricción?').text()).toContain(
      'Solo limita la zona geográfica de reventa',
    )
    const vinculacion = grupo(wrapper, '¿Hay vinculación?')
    expect(vinculacion.findAll('input[type="checkbox"]')).toHaveLength(8)
    expect(vinculacion.text()).toContain('Son de la misma familia')
    expect(campo(wrapper, 'Seguro de transporte').exists()).toBe(true)
    expect(wrapper.text()).toContain('Fundamento: Art. 64 LA')
  })

  it('envía las respuestas con su tipo', async () => {
    const wrapper = mount(PreguntasForm, { props: { preguntas: PREGUNTAS } })
    await elegir(wrapper, '¿Hay compraventa?', 'No')
    await elegir(wrapper, '¿De qué tipo es la restricción?', 'Otra')
    await elegir(
      wrapper,
      '¿Hay vinculación?',
      'Ambas son controladas directa o indirectamente por una tercera persona.',
    )
    await campo(wrapper, 'Seguro de transporte').setValue('1,250.50')

    await wrapper.find('form').trigger('submit')

    expect(wrapper.emitted('enviar')[0][0]).toEqual({
      hay_compraventa: false,
      restriccion_tipo: 'otra',
      vinculacion_supuestos: [6],
      seguro: '1250.50',
    })
  })

  it('permite contestar una lista sin marcar nada', async () => {
    const wrapper = mount(PreguntasForm, { props: { preguntas: [PREGUNTAS[2]] } })

    await wrapper.find('form').trigger('submit')

    expect(wrapper.emitted('enviar')[0][0]).toEqual({ vinculacion_supuestos: [] })
  })

  it('no envía si falta contestar', async () => {
    const wrapper = mount(PreguntasForm, { props: { preguntas: PREGUNTAS } })

    await wrapper.find('form').trigger('submit')

    expect(wrapper.emitted('enviar')).toBeUndefined()
    expect(wrapper.text()).toContain('Elige sí o no.')
    expect(wrapper.text()).toContain('Elige una opción.')
    expect(wrapper.text()).toContain('Escribe un monto')
  })

  it('reinicia las respuestas cuando llegan preguntas nuevas', async () => {
    const wrapper = mount(PreguntasForm, { props: { preguntas: [PREGUNTAS[3]] } })
    await campo(wrapper, 'Seguro de transporte').setValue('10')

    await wrapper.setProps({ preguntas: [pregunta('flete', 'decimal', 'Flete')] })
    await wrapper.find('form').trigger('submit')

    expect(wrapper.emitted('enviar')).toBeUndefined()
  })
})
