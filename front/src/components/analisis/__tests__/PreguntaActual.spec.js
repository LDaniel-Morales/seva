import { afterEach, describe, expect, it } from 'vitest'
import { nextTick } from 'vue'
import { mount } from '@vue/test-utils'
import { createMemoryHistory, createRouter } from 'vue-router'

import { routes } from '@/router'
import PreguntaActual from '../PreguntaActual.vue'

const pregunta = {
  hecho: 'restriccion_existe',
  tipo: 'bool',
  texto: '¿Existen restricciones a la enajenación o utilización de las mercancías?',
  fundamento: 'Art. 67 fr. I LA',
  ayuda: {
    simple: 'El comprador debe poder usar y revender la mercancía libremente.',
    ejemplo: 'El vendedor prohíbe revender fuera de Veracruz.',
    articulo: 'Art. 67 fr. I LA',
  },
}

let wrapper
async function montar(props = {}) {
  const router = createRouter({ history: createMemoryHistory(), routes })
  wrapper = mount(PreguntaActual, {
    props: { pregunta, ...props },
    attachTo: document.body,
    global: { plugins: [router] },
  })
  return wrapper
}

const boton = (texto) => wrapper.findAll('button').find((b) => b.text() === texto)
const panel = () => document.body.querySelector('[role="dialog"]')

describe('PreguntaActual', () => {
  afterEach(() => wrapper?.unmount())

  it('responde Sí o No', async () => {
    await montar()
    await boton('No').trigger('click')
    expect(wrapper.emitted('responder')[0]).toEqual([false])
  })

  it('"¿Qué significa esto?" abre la explicación con su ejemplo y el enlace al artículo', async () => {
    await montar()
    expect(panel()).toBeNull()

    await boton('¿Qué significa esto?').trigger('click')

    expect(panel().textContent).toContain(pregunta.texto)
    expect(panel().textContent).toContain(pregunta.ayuda.simple)
    expect(panel().textContent).toContain('Ejemplo')
    expect(panel().textContent).toContain(pregunta.ayuda.ejemplo)
    const enlace = panel().querySelector('a')
    expect(enlace.textContent.trim()).toBe('Ver artículo en Marco legal')
    expect(enlace.getAttribute('href')).toBe('/marco-legal?art=67')
  })

  it('sin artículo de la Ley Aduanera no ofrece el enlace', async () => {
    await montar({
      pregunta: {
        ...pregunta,
        hecho: 'tipo_cambio',
        ayuda: { simple: 'Tipo de cambio del DOF.', articulo: 'Art. 20 CFF' },
      },
    })
    await boton('¿Qué significa esto?').trigger('click')
    expect(panel().textContent).not.toContain('Ejemplo')
    expect(panel().querySelector('a')).toBeNull()
  })

  it('sin ayuda no muestra el botón', async () => {
    await montar({ pregunta: { ...pregunta, ayuda: undefined } })
    expect(boton('¿Qué significa esto?')).toBeUndefined()
  })

  it('al cambiar de pregunta lleva el foco a la nueva', async () => {
    await montar()
    await wrapper.setProps({
      pregunta: { ...pregunta, hecho: 'condicion_existe', texto: '¿Hay condiciones?' },
    })
    await nextTick()
    expect(document.activeElement).toBe(wrapper.find('.pregunta__texto').element)
  })
})
