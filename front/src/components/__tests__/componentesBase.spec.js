import { describe, it, expect } from 'vitest'
import { mount } from '@vue/test-utils'

import BaseButton from '../BaseButton.vue'
import BaseCard from '../BaseCard.vue'
import BaseAlert from '../BaseAlert.vue'
import BaseCurrencyInput from '../BaseCurrencyInput.vue'
import BaseInput from '../BaseInput.vue'
import BasePill from '../BasePill.vue'
import EyebrowLabel from '../EyebrowLabel.vue'

describe('EyebrowLabel', () => {
  it('muestra el contenido del slot', () => {
    const wrapper = mount(EyebrowLabel, { slots: { default: 'Capa 1 • Aplicabilidad' } })

    expect(wrapper.text()).toBe('Capa 1 • Aplicabilidad')
  })
})

describe('BaseCard', () => {
  it('muestra eyebrow, título y contenido', () => {
    const wrapper = mount(BaseCard, {
      props: { eyebrow: 'Capa 2', titulo: 'Valor en aduana' },
      slots: { default: '<p>Desglose</p>' },
    })

    expect(wrapper.find('.eyebrow').text()).toBe('Capa 2')
    expect(wrapper.find('h2').text()).toBe('Valor en aduana')
    expect(wrapper.text()).toContain('Desglose')
  })

  it('omite el encabezado si no recibe eyebrow ni título', () => {
    const wrapper = mount(BaseCard, { slots: { default: 'Contenido' } })

    expect(wrapper.find('header').exists()).toBe(false)
  })
})

describe('BaseButton', () => {
  it('aplica la variante y emite click', async () => {
    const wrapper = mount(BaseButton, {
      props: { variante: 'secundario' },
      slots: { default: 'Cancelar' },
    })

    await wrapper.trigger('click')

    expect(wrapper.classes()).toContain('boton--secundario')
    expect(wrapper.attributes('type')).toBe('button')
    expect(wrapper.emitted('click')).toHaveLength(1)
  })

  it('se deshabilita con la prop disabled', () => {
    const wrapper = mount(BaseButton, { props: { disabled: true } })

    expect(wrapper.attributes('disabled')).toBeDefined()
  })
})

describe('BaseButton · variantes del sistema de diseño', () => {
  it('aplica tamaño, ancho completo e íconos', () => {
    const wrapper = mount(BaseButton, {
      props: { variante: 'fantasma', tamano: 'lg', bloque: true, iconoDerecha: 'arrow-right' },
      slots: { default: 'Continuar' },
    })

    expect(wrapper.classes()).toEqual(
      expect.arrayContaining(['boton--fantasma', 'boton--lg', 'boton--bloque']),
    )
    expect(wrapper.find('i.ph-arrow-right').exists()).toBe(true)
  })
})

describe('BaseCard · variantes', () => {
  it('la oscura muestra la etiqueta menta y el eyebrow en tono oscuro', () => {
    const wrapper = mount(BaseCard, {
      props: { variante: 'oscura', etiqueta: 'Método sugerido · 2', eyebrow: 'Cascada' },
    })

    expect(wrapper.classes()).toContain('tarjeta--oscura')
    expect(wrapper.find('.tarjeta__etiqueta').text()).toBe('Método sugerido · 2')
    expect(wrapper.find('.eyebrow').classes()).toContain('eyebrow--oscuro')
  })
})

describe('EyebrowLabel · barra', () => {
  it('dibuja la línea solo cuando se pide', () => {
    expect(mount(EyebrowLabel).find('.eyebrow__barra').exists()).toBe(false)
    expect(
      mount(EyebrowLabel, { props: { barra: true } })
        .find('.eyebrow__barra')
        .exists(),
    ).toBe(true)
  })
})

describe('BasePill', () => {
  it('aplica el tono de estado', () => {
    const wrapper = mount(BasePill, {
      props: { variante: 'exito' },
      slots: { default: 'Concluida' },
    })

    expect(wrapper.classes()).toContain('pildora--exito')
    expect(wrapper.text()).toBe('Concluida')
  })
})

describe('BaseAlert', () => {
  it('usa role="alert" en errores y status en lo demás', () => {
    const error = mount(BaseAlert, { props: { tono: 'error', titulo: 'No se pudo guardar' } })
    const aviso = mount(BaseAlert, {
      props: { tono: 'advertencia', titulo: 'Incoterm EXW: agrega flete y seguro' },
      slots: { default: 'El precio no incluye el transporte (Art. 65 fr. I).' },
    })

    expect(error.attributes('role')).toBe('alert')
    expect(aviso.attributes('role')).toBe('status')
    expect(aviso.classes()).toContain('aviso--advertencia')
    expect(aviso.text()).toContain('Art. 65 fr. I')
  })

  it('emite cerrar cuando es cerrable', async () => {
    const wrapper = mount(BaseAlert, { props: { cerrable: true, titulo: 'Aviso' } })

    await wrapper.find('button').trigger('click')

    expect(wrapper.emitted('cerrar')).toHaveLength(1)
  })
})

describe('BaseField', () => {
  it('muestra el error en lugar de la ayuda y lo enlaza al control', () => {
    const wrapper = mount(BaseInput, {
      props: { etiqueta: 'RFC del importador', ayuda: '12 o 13 caracteres', error: 'RFC inválido' },
    })
    const input = wrapper.find('input')

    expect(wrapper.text()).toContain('RFC inválido')
    expect(wrapper.text()).not.toContain('12 o 13 caracteres')
    expect(input.attributes('aria-invalid')).toBe('true')
    expect(wrapper.find(`#${CSS.escape(input.attributes('aria-describedby'))}`).text()).toBe(
      'RFC inválido',
    )
  })
})

describe('BaseCurrencyInput', () => {
  it('acepta solo cifras y separadores, y cambia la moneda', async () => {
    const wrapper = mount(BaseCurrencyInput, {
      props: {
        etiqueta: 'Precio pagado',
        monedas: ['USD', 'EUR', 'MXN'],
        modelValue: '',
        'onUpdate:modelValue': (v) => wrapper.setProps({ modelValue: v }),
        moneda: 'USD',
        'onUpdate:moneda': (v) => wrapper.setProps({ moneda: v }),
      },
    })

    await wrapper.find('input').setValue('12,500.00 USD')
    await wrapper.find('select').setValue('EUR')

    expect(wrapper.props('modelValue')).toBe('12,500.00')
    expect(wrapper.props('moneda')).toBe('EUR')
  })

  it('con una sola moneda la muestra fija', () => {
    const wrapper = mount(BaseCurrencyInput, { props: { etiqueta: 'Flete', monedas: ['EUR'] } })

    expect(wrapper.find('select').exists()).toBe(false)
    expect(wrapper.find('.moneda__codigo').text()).toBe('EUR')
  })
})
