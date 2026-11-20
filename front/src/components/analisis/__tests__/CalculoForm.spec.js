import { afterEach, describe, expect, it } from 'vitest'
import { mount } from '@vue/test-utils'
import { createMemoryHistory, createRouter } from 'vue-router'

import { routes } from '@/router'
import CalculoForm from '../CalculoForm.vue'

const monto = (hecho, articulo, texto = `¿${hecho}?`) => ({
  hecho,
  texto,
  tipo: 'decimal',
  capa: 'C2',
  ayuda: { simple: `Ayuda de ${hecho}.`, articulo },
})

const PREGUNTAS = [
  monto('flete_internacional', 'Art. 65 fr. I d) LA', 'Flete internacional'),
  monto('pagos_indirectos', 'Art. 64 LA'),
  monto('intereses_desglosados', 'Art. 66 LA', 'Intereses desglosados'),
  {
    hecho: 'intereses_pactados_por_escrito',
    texto: '¿Los intereses se pactaron por escrito?',
    tipo: 'bool',
    capa: 'C2',
    ayuda: { simple: 'Debe constar por escrito.', articulo: 'Art. 66 LA' },
  },
]

let wrapper
function montar(preguntas = PREGUNTAS) {
  const router = createRouter({ history: createMemoryHistory(), routes })
  wrapper = mount(CalculoForm, {
    props: { preguntas, moneda: 'EUR' },
    attachTo: document.body,
    global: { plugins: [router] },
  })
  return wrapper
}
const campo = (hecho) => wrapper.find(`#calculo-${hecho}`)
const boton = (texto, base = wrapper) => base.findAll('button').find((b) => b.text() === texto)

describe('CalculoForm', () => {
  afterEach(() => wrapper?.unmount())

  it('agrupa los conceptos en incrementables y no integrables con la moneda de la factura', () => {
    montar()
    const grupos = wrapper.findAll('.grupo')
    expect(grupos.map((g) => g.find('.grupo__titulo').text())).toEqual([
      'Incrementables',
      'No integrables',
    ])
    expect(grupos[0].findAll('.concepto')).toHaveLength(2)
    expect(grupos[1].text()).toContain('Intereses desglosados')
    expect(wrapper.find('.monto__moneda').text()).toBe('EUR')
  })

  it('envía los montos como texto y los vacíos como 0', async () => {
    montar()
    await campo('flete_internacional').setValue('1,250.50')
    await boton('No', wrapper.findAll('.concepto')[3]).trigger('click')

    await wrapper.find('form').trigger('submit')

    expect(wrapper.emitted('enviar')[0][0]).toEqual({
      flete_internacional: '1250.50',
      pagos_indirectos: '0',
      intereses_desglosados: '0',
      intereses_pactados_por_escrito: false,
    })
  })

  it('pide contestar sí o no antes de calcular', async () => {
    montar()
    await wrapper.find('form').trigger('submit')
    expect(wrapper.emitted('enviar')).toBeUndefined()
    expect(wrapper.find('[role="alert"]').text()).toBe('Elija sí o no.')
  })

  it('abre la explicación de un concepto', async () => {
    montar()
    await wrapper.findAll('.concepto__explicar')[0].trigger('click')
    const panel = document.body.querySelector('[role="dialog"]')
    expect(panel.textContent).toContain('Ayuda de flete_internacional.')
    expect(panel.querySelector('a').getAttribute('href')).toBe('/marco-legal?art=65')
  })
})
