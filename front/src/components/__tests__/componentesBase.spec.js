import { describe, it, expect } from 'vitest'
import { mount } from '@vue/test-utils'

import BaseButton from '../BaseButton.vue'
import BaseCard from '../BaseCard.vue'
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
