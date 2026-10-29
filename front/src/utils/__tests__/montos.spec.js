import { describe, expect, it } from 'vitest'

import { esPositivo, formatearMonto, normalizarMonto } from '../montos'

describe('normalizarMonto', () => {
  it.each([
    ['4821.00', '4821.00'],
    [' 4,821.00 ', '4821.00'],
    ['0', '0'],
    ['21.0000', '21.0000'],
  ])('acepta %s', (texto, esperado) => {
    expect(normalizarMonto(texto)).toBe(esperado)
  })

  it.each(['', 'abc', '-5', '4.8.2', '1e5', null])('rechaza %s', (texto) => {
    expect(normalizarMonto(texto)).toBeNull()
  })
})

describe('esPositivo', () => {
  it('distingue cero de un monto positivo', () => {
    expect(esPositivo('0.00')).toBe(false)
    expect(esPositivo('0.01')).toBe(true)
    expect(esPositivo(null)).toBe(false)
  })
})

describe('formatearMonto', () => {
  it('agrega separadores de miles y redondea para mostrar', () => {
    expect(formatearMonto('127491.000000')).toBe('127,491.00')
    expect(formatearMonto('21.0000', 4)).toBe('21.0000')
    expect(formatearMonto('950.005')).toBe('950.01')
    expect(formatearMonto('1234567.899')).toBe('1,234,567.90')
    expect(formatearMonto('-30.5')).toBe('-30.50')
    expect(formatearMonto('7', 0)).toBe('7')
    expect(formatearMonto(null)).toBe('—')
  })
})
