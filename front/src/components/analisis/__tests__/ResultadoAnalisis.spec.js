import { describe, expect, it } from 'vitest'
import { mount } from '@vue/test-utils'

import ResultadoAnalisis from '../ResultadoAnalisis.vue'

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

describe('ResultadoAnalisis', () => {
  it('muestra método, valor, desglose y notas', () => {
    const texto = mount(ResultadoAnalisis, { props: { resultado: RESULTADO } }).text()

    expect(texto).toContain('Método 1')
    expect(texto).toContain('$ 127,491.00')
    expect(texto).toContain('+ Seguro de transporte')
    expect(texto).toContain('Origen preferencial')
    expect(texto).toContain('Base de conocimiento v0.1.1')
  })

  it('muestra la explicación paso a paso con su fundamento', () => {
    const traza = mount(ResultadoAnalisis, { props: { resultado: RESULTADO } }).find('.traza')

    expect(traza.find('summary').text()).toBe('Ver las 1 reglas aplicadas, en orden')
    expect(traza.text()).toContain('C1-F1-00')
    expect(traza.text()).toContain('Capa 1 • Aplicabilidad')
    expect(traza.text()).toContain('Fundamento: Art. 67 fr. I LA')
  })

  it('muestra los datos de la factura cuando recibe la entrada', () => {
    const texto = mount(ResultadoAnalisis, {
      props: { resultado: RESULTADO, entrada: ENTRADA },
    }).text()

    expect(texto).toContain('4,821.00 EUR')
    expect(texto).toContain('Origen preferencial declaradoSí')
  })

  it('aclara que los métodos 2 a 6 no calculan el valor', () => {
    const resultado = { ...RESULTADO, metodo_sugerido: 3, valor_aduana: null }

    const texto = mount(ResultadoAnalisis, { props: { resultado } }).text()

    expect(texto).toContain('Valor de transacción de mercancías similares')
    expect(texto).toContain('el valor se determina aparte')
    expect(texto).not.toContain('Valor en aduana (MXN)')
  })
})
