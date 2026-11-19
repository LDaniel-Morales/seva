import { describe, it, expect } from 'vitest'
import { mount } from '@vue/test-utils'

import SevaIcon from '../SevaIcon.vue'

describe('SevaIcon', () => {
  it('es decorativo por defecto y usa el peso light', () => {
    const icono = mount(SevaIcon, { props: { nombre: 'book-open' } }).find('i')

    expect(icono.classes()).toEqual(expect.arrayContaining(['ph-light', 'ph-book-open']))
    expect(icono.attributes('aria-hidden')).toBe('true')
    expect(icono.attributes('style')).toContain('font-size: 20px')
  })

  it('se anuncia como imagen cuando recibe etiqueta', () => {
    const icono = mount(SevaIcon, {
      props: { nombre: 'x', peso: 'bold', tamano: 16, etiqueta: 'Cerrar' },
    }).find('i')

    expect(icono.classes()).toContain('ph-bold')
    expect(icono.attributes('role')).toBe('img')
    expect(icono.attributes('aria-label')).toBe('Cerrar')
    expect(icono.attributes('aria-hidden')).toBeUndefined()
  })
})
