import { describe, expect, it } from 'vitest'
import { mount } from '@vue/test-utils'

import { campo, elegir } from '@/__tests__/ayudantes'
import DatosOperacionForm from '../DatosOperacionForm.vue'

async function llenar(wrapper, { moneda = 'EUR' } = {}) {
  await campo(wrapper, 'RFC del importador').setValue('ime140822kq7')
  await campo(wrapper, 'Fracción arancelaria').setValue('8467.19.99')
  await campo(wrapper, 'Descripción de la mercancía').setValue('Equipo neumático')
  await campo(wrapper, 'Precio pagado').setValue('4,821.00')
  await wrapper.find('select[aria-label="Moneda de precio pagado"]').setValue(moneda)
  await campo(wrapper, 'Incoterm').setValue('EXW')
  await campo(wrapper, 'Embalaje ya facturado').setValue('100.00')
  await elegir(wrapper, '¿La factura incluye una declaración de origen preferencial?', 'Sí')
}

describe('DatosOperacionForm', () => {
  it('envía operación, factura y tipo de cambio con montos como texto', async () => {
    const wrapper = mount(DatosOperacionForm)
    await llenar(wrapper)
    await campo(wrapper, 'Tipo de cambio (DOF)').setValue('21.0000')
    await campo(wrapper, 'Fecha de entrada').setValue('2026-10-13')

    await wrapper.find('form').trigger('submit')

    expect(wrapper.emitted('enviar')[0][0]).toEqual({
      operacion: {
        rfc_importador: 'IME140822KQ7',
        fraccion_arancelaria: '8467.19.99',
        descripcion_mercancia: 'Equipo neumático',
        fecha_entrada: '2026-10-13',
      },
      factura: {
        precio_total: '4821.00',
        moneda: 'EUR',
        incoterm: 'EXW',
        embalaje_en_factura: '100.00',
        origen_preferencial_declarado: true,
      },
      respuestas: { tipo_cambio: '21.0000' },
      borrador: false,
    })
  })

  it('"Guardar borrador" envía los mismos datos marcados como borrador', async () => {
    const wrapper = mount(DatosOperacionForm)
    await llenar(wrapper, { moneda: 'MXN' })

    await wrapper
      .findAll('button')
      .find((b) => b.text() === 'Guardar borrador')
      .trigger('click')

    const enviado = wrapper.emitted('enviar')[0][0]
    expect(enviado.borrador).toBe(true)
    expect(enviado.respuestas).toEqual({})
  })

  it('con MXN no pide tipo de cambio', async () => {
    const wrapper = mount(DatosOperacionForm)

    await wrapper.find('select[aria-label="Moneda de precio pagado"]').setValue('MXN')

    expect(wrapper.text()).not.toContain('Tipo de cambio (DOF)')
  })

  it('explica el Incoterm elegido debajo del campo', async () => {
    const wrapper = mount(DatosOperacionForm)

    await campo(wrapper, 'Incoterm').setValue('FOB')

    expect(wrapper.text()).toContain(
      'El precio incluye la entrega al transportista o a bordo en origen; se suman flete',
    )
  })

  it('muestra los errores del prototipo y no envía', async () => {
    const wrapper = mount(DatosOperacionForm)
    await campo(wrapper, 'RFC del importador').setValue('XX')
    await campo(wrapper, 'Fracción arancelaria').setValue('84671999')

    await wrapper.find('form').trigger('submit')

    expect(wrapper.emitted('enviar')).toBeUndefined()
    expect(wrapper.text()).toContain('Ingrese un RFC válido de 12 o 13 caracteres.')
    expect(wrapper.text()).toContain('Ingrese 8 dígitos (0000.00.00) y, en su caso, el NICO.')
    expect(wrapper.text()).toContain('Describa la mercancía.')
    expect(wrapper.text()).toContain('Ingrese un precio mayor a cero.')
    expect(wrapper.text()).toContain('Ingrese el tipo de cambio publicado en el DOF.')
  })

  it('envía las partidas capturadas a mano y avisa si su suma no coincide', async () => {
    const wrapper = mount(DatosOperacionForm)
    await llenar(wrapper, { moneda: 'MXN' })
    const agregar = () =>
      wrapper
        .findAll('button')
        .find((b) => b.text() === 'Agregar partida')
        .trigger('click')

    await agregar()
    await wrapper.find('[aria-label="Descripción de la partida 1"]').setValue('Compresor')
    await wrapper.find('[aria-label="Cantidad de la partida 1"]').setValue('10')
    await wrapper.find('[aria-label="Precio unitario de la partida 1"]').setValue('472.10')
    expect(wrapper.find('[aria-label="Importe de la partida 1"]').attributes('placeholder')).toBe(
      '4,721.00',
    )
    expect(wrapper.find('.partidas__aviso').text()).toContain('no coincide con el precio pagado')

    await agregar()
    await wrapper.find('[aria-label="Descripción de la partida 2"]').setValue('Embalaje')
    await wrapper.find('[aria-label="Importe de la partida 2"]').setValue('100.00')
    expect(wrapper.find('.partidas__suma').text()).toBe('4,821.00 MXN')
    expect(wrapper.find('.partidas__aviso').exists()).toBe(false)

    await wrapper.find('form').trigger('submit')
    expect(wrapper.emitted('enviar')[0][0].factura.partidas).toEqual([
      { descripcion: 'Compresor', cantidad: '10', precio_unitario: '472.10', importe: '4721.00' },
      { descripcion: 'Embalaje', importe: '100.00' },
    ])
  })

  it('no envía si una partida tiene errores y permite quitarla', async () => {
    const wrapper = mount(DatosOperacionForm)
    await llenar(wrapper, { moneda: 'MXN' })
    await wrapper
      .findAll('button')
      .find((b) => b.text() === 'Agregar partida')
      .trigger('click')
    await wrapper.find('[aria-label="Cantidad de la partida 1"]').setValue('2')

    await wrapper.find('form').trigger('submit')
    expect(wrapper.emitted('enviar')).toBeUndefined()
    expect(wrapper.find('.partidas__errores').text()).toBe('Partida 1: Describa la partida.')

    await wrapper.find('.partidas__quitar').trigger('click')
    await wrapper.find('form').trigger('submit')
    expect(wrapper.emitted('enviar')[0][0].factura.partidas).toBeUndefined()
  })

  it('muestra para corregir las partidas que ya traía la factura', async () => {
    const wrapper = mount(DatosOperacionForm, {
      props: {
        inicial: {
          operacion: { rfc_importador: 'IME140822KQ7' },
          factura: {
            precio_total: '4821.00',
            moneda: 'EUR',
            partidas: [{ descripcion: 'Compresor', importe: '4721.00' }],
          },
        },
      },
    })
    expect(campo(wrapper, 'RFC del importador').element.value).toBe('IME140822KQ7')
    const descripcion = wrapper.find('[aria-label="Descripción de la partida 1"]')
    expect(descripcion.element.value).toBe('Compresor')
    await descripcion.setValue('Compresor de tornillo')
    expect(wrapper.find('.partidas__suma').text()).toBe('4,721.00 EUR')
  })
})
