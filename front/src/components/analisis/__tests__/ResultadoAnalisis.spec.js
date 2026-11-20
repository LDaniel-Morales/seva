import { describe, expect, it } from 'vitest'
import { mount as montarSinRouter } from '@vue/test-utils'
import { createMemoryHistory, createRouter } from 'vue-router'

import { routes } from '@/router'

import ResultadoAnalisis from '../ResultadoAnalisis.vue'

// Las citas de la ley son enlaces, así que el componente necesita el router.
const mount = (componente, opciones = {}) =>
  montarSinRouter(componente, {
    ...opciones,
    global: { plugins: [createRouter({ history: createMemoryHistory(), routes })] },
  })

const RESULTADO = {
  metodo_sugerido: 1,
  metodos_descartados: [],
  valor_aduana: {
    moneda: 'EUR',
    moneda_factura: '6071.00',
    tipo_cambio: '21.0000',
    mxn: '127491.000000',
  },
  incrementables: [
    { concepto: 'seguro', descripcion: 'Seguro de transporte', monto: '25.00', regla: 'C2-INC-05' },
  ],
  no_integrables: [],
  notas: [{ texto: 'Origen preferencial', regla: 'C2-NOT-01', fundamento: 'Arts. 64 a 66 LA' }],
  traza: [
    {
      orden: 1,
      regla: 'C1-F1-00',
      modulo: 'C1',
      nombre: 'Sin restricciones',
      explicacion: 'El vendedor no impone restricciones.',
      fundamento: 'Art. 67 fr. I LA',
    },
  ],
  preguntas_pendientes: [],
  version_base: '0.1.1',
}

const ENTRADA = {
  factura: {
    precio_total: '4821.00',
    moneda: 'EUR',
    incoterm: 'EXW',
    embalaje_en_factura: '100.00',
    origen_preferencial_declarado: true,
  },
  respuestas: {},
}

async function abrir(wrapper, texto) {
  await wrapper
    .findAll('[role="tab"]')
    .find((t) => t.text() === texto)
    .trigger('click')
}

describe('ResultadoAnalisis', () => {
  it('muestra el método con su fundamento y el valor en aduana', () => {
    const encabezado = mount(ResultadoAnalisis, { props: { resultado: RESULTADO } }).find(
      '.resultado__encabezado',
    )

    expect(encabezado.text()).toContain('Método aplicable')
    expect(encabezado.text()).toContain('Método 1, Valor de transacción')
    expect(encabezado.text()).toContain('Arts. 64, 65, 66 y 56 LA')
    expect(encabezado.text()).toContain('$ 127,491.00 MXN')
  })

  it('la explicación lista las reglas aplicadas con su cita', () => {
    const wrapper = mount(ResultadoAnalisis, { props: { resultado: RESULTADO } })
    const paso = wrapper.find('.explicacion__paso')

    expect(wrapper.find('[aria-selected="true"]').text()).toBe('Explicación')
    expect(paso.text()).toContain('Sin restricciones.')
    expect(paso.text()).toContain('El vendedor no impone restricciones.')
    const cita = paso.find('a.cita')
    expect(cita.text()).toBe('Art. 67 fr. I LA')
    expect(cita.attributes('href')).toBe('/marco-legal?art=67')
  })

  it('el cálculo desglosa precio, ajustes, tipo de cambio y valor', async () => {
    const wrapper = mount(ResultadoAnalisis, { props: { resultado: RESULTADO, entrada: ENTRADA } })

    await abrir(wrapper, 'Cálculo')
    // Sin espacios para comparar celda por celda.
    const filas = wrapper.findAll('.calculo__fila').map((f) => f.text().replace(/\s+/g, ''))

    expect(filas).toContain('PreciopagadoArt.64LA4,821.00EUR')
    // Los incrementables van plegados en una fila con su suma.
    expect(filas).toContain('+Incrementables(1)VerdetalleArt.65LA25.00')
    expect(filas.some((f) => f.startsWith('Segurodetransporte'))).toBe(false)
    await wrapper.find('.calculo__plegar').trigger('click')
    expect(wrapper.find('.calculo__plegar').attributes('aria-expanded')).toBe('true')
    expect(wrapper.find('.calculo__fila--detalle').text()).toContain('Seguro de transporte')
    const visibles = wrapper.findAll('.calculo__fila').map((f) => f.text().replace(/\s+/g, ''))
    expect(visibles).toContain('=Subtotal6,071.00EUR')
    expect(visibles).toContain('×TipodecambioArt.56LA21.0000')
    expect(visibles.at(-1)).toBe('=Valorenaduana127,491.00MXN')
  })

  it('las notas incluyen los métodos descartados', async () => {
    const resultado = {
      ...RESULTADO,
      metodos_descartados: [
        { metodo: 1, regla: 'C1-F0-01', motivo: 'No hubo compraventa.', fundamento: 'Art. 64 LA' },
      ],
    }
    const wrapper = mount(ResultadoAnalisis, { props: { resultado } })

    await abrir(wrapper, 'Notas')

    expect(wrapper.text()).toContain('Método 1 descartado. No hubo compraventa.')
    expect(wrapper.text()).toContain('Origen preferencial')
  })

  it('muestra los datos de la factura en su submenú', async () => {
    const wrapper = mount(ResultadoAnalisis, { props: { resultado: RESULTADO, entrada: ENTRADA } })

    await abrir(wrapper, 'Datos de la factura')

    expect(wrapper.text()).toContain('4,821.00 EUR')
    expect(wrapper.text()).toContain('Origen preferencial declaradoSí')
  })

  it('en los métodos 2 a 6 no calcula el valor', async () => {
    const resultado = { ...RESULTADO, metodo_sugerido: 3, valor_aduana: null, notas: [] }
    const wrapper = mount(ResultadoAnalisis, { props: { resultado } })

    expect(wrapper.find('.resultado__encabezado').text()).toContain(
      'Método 3, Valor de transacción de mercancías similares',
    )
    expect(wrapper.find('.resultado__cifra').text()).toBe('Sin cálculo')
    expect(wrapper.findAll('[role="tab"]').map((t) => t.text())).toEqual(['Explicación', 'Cálculo'])

    expect(wrapper.find('.resultado__etiqueta').text()).toBe('Método sugerido')

    await abrir(wrapper, 'Cálculo')
    expect(wrapper.find('.sin-calculo').text()).toContain(
      'SEVA sugiere el método y no calcula el valor',
    )
  })

  it('en el método 6 explica lo que no puede usarse como base', async () => {
    const nota = {
      texto: 'No pueden usarse como base: precios de mercancías producidas en México.',
      regla: 'CM-M6-01',
      fundamento: 'Art. 78 LA',
    }
    const resultado = { ...RESULTADO, metodo_sugerido: 6, valor_aduana: null, notas: [nota] }
    const wrapper = mount(ResultadoAnalisis, { props: { resultado } })

    await abrir(wrapper, 'Cálculo')
    expect(wrapper.find('.sin-calculo').text()).toContain(nota.texto)
  })
})
