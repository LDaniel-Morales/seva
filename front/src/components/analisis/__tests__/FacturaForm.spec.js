import { describe, expect, it } from 'vitest'
import { mount } from '@vue/test-utils'

import { campo, elegir } from '@/__tests__/ayudantes'
import FacturaForm from '../FacturaForm.vue'

async function llenar(wrapper, { moneda = 'EUR' } = {}) {
  await campo(wrapper, 'Total de la factura').setValue('4,821.00')
  await campo(wrapper, 'Moneda').setValue(moneda)
  await campo(wrapper, 'Incoterm').setValue('EXW')
  await campo(wrapper, 'Embalaje ya facturado').setValue('100.00')
  await elegir(wrapper, '¿La factura incluye una declaración de origen preferencial?', 'Sí')
}

describe('FacturaForm', () => {
  it('envía la factura con montos como texto y el tipo de cambio como respuesta', async () => {
    const wrapper = mount(FacturaForm)
    await llenar(wrapper)
    await campo(wrapper, 'Tipo de cambio a pesos').setValue('21.0000')

    await wrapper.find('form').trigger('submit')

    expect(wrapper.emitted('enviar')[0][0]).toEqual({
      factura: {
        precio_total: '4821.00',
        moneda: 'EUR',
        incoterm: 'EXW',
        embalaje_en_factura: '100.00',
        origen_preferencial_declarado: true,
      },
      respuestas: { tipo_cambio: '21.0000' },
    })
  })

  it('solo pide el tipo de cambio si la moneda no es MXN', async () => {
    const wrapper = mount(FacturaForm)
    await llenar(wrapper, { moneda: 'MXN' })

    expect(wrapper.text()).not.toContain('Tipo de cambio a pesos')
    await wrapper.find('form').trigger('submit')
    expect(wrapper.emitted('enviar')[0][0].respuestas).toEqual({})
  })

  it('muestra los errores y no envía si faltan datos', async () => {
    const wrapper = mount(FacturaForm)

    await wrapper.find('form').trigger('submit')

    expect(wrapper.emitted('enviar')).toBeUndefined()
    expect(wrapper.text()).toContain('Escribe un monto mayor que 0')
    expect(wrapper.text()).toContain('Elige la moneda de la factura.')
    expect(wrapper.text()).toContain('Indica si la factura declara origen preferencial.')
  })

  it('incluye las partidas capturadas', async () => {
    const wrapper = mount(FacturaForm)
    await llenar(wrapper, { moneda: 'MXN' })
    await wrapper
      .findAll('button')
      .find((b) => b.text() === 'Agregar partida')
      .trigger('click')
    await campo(wrapper, 'Descripción').setValue('Caja de madera')
    await campo(wrapper, 'Importe').setValue('100.00')

    await wrapper.find('form').trigger('submit')

    expect(wrapper.emitted('enviar')[0][0].factura.partidas).toEqual([
      { descripcion: 'Caja de madera', importe: '100.00' },
    ])
  })

  it('exige descripción en cada partida', async () => {
    const wrapper = mount(FacturaForm)
    await llenar(wrapper, { moneda: 'MXN' })
    await wrapper
      .findAll('button')
      .find((b) => b.text() === 'Agregar partida')
      .trigger('click')

    await wrapper.find('form').trigger('submit')

    expect(wrapper.emitted('enviar')).toBeUndefined()
    expect(wrapper.text()).toContain('Cada partida necesita descripción.')
  })
})
