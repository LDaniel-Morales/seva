import { describe, expect, it } from 'vitest'

import { mismoMonto, multiplicarMontos, sumarMontos } from '../montos'
import { aFila, filaVacia, importeDe, prepararPartidas, sumaPartidas } from '../partidas'

const fila = (datos) => ({ ...filaVacia(), ...datos })

describe('aritmética exacta de montos', () => {
  it('multiplica y suma sin errores de punto flotante', () => {
    expect(multiplicarMontos('3', '0.1')).toBe('0.3')
    expect(multiplicarMontos('12', '401.75')).toBe('4821.00')
    expect(sumarMontos(['0.1', '0.2'])).toBe('0.3')
    expect(sumarMontos(['4721', '100.00'])).toBe('4821.00')
  })

  it('compara el valor y no el texto', () => {
    expect(mismoMonto('4821', '4821.00')).toBe(true)
    expect(mismoMonto('4821.01', '4821')).toBe(false)
  })
})

describe('partidas', () => {
  it('calcula el importe con cantidad × precio unitario si no se capturó', () => {
    expect(importeDe(fila({ cantidad: '10', precio_unitario: '472.10' }))).toBe('4721.00')
    expect(importeDe(fila({ cantidad: '10', precio_unitario: '1', importe: '9.50' }))).toBe('9.50')
    expect(importeDe(fila({ cantidad: '10' }))).toBeNull()
  })

  it('suma los importes conocidos', () => {
    const filas = [
      fila({ cantidad: '10', precio_unitario: '472.10' }),
      fila({ importe: '100.00' }),
      fila({ descripcion: 'Sin importe' }),
    ]
    expect(sumaPartidas(filas)).toBe('4821.00')
    expect(sumaPartidas([fila({ descripcion: 'x' })])).toBeNull()
  })

  it('convierte las filas al contrato e ignora las vacías', () => {
    const { partidas, errores } = prepararPartidas([
      fila({ descripcion: ' Compresor ', cantidad: '10', precio_unitario: '472.10', origen: 'IT' }),
      filaVacia(),
      fila({ descripcion: 'Embalaje', importe: '1,000.00' }),
    ])
    expect(errores).toEqual({})
    expect(partidas).toEqual([
      {
        descripcion: 'Compresor',
        cantidad: '10',
        precio_unitario: '472.10',
        importe: '4721.00',
        origen: 'IT',
      },
      { descripcion: 'Embalaje', importe: '1000.00' },
    ])
  })

  it('señala la fila sin descripción o con montos inválidos', () => {
    const { partidas, errores } = prepararPartidas([
      fila({ cantidad: '2' }),
      fila({ descripcion: 'Válvula', precio_unitario: 'diez' }),
    ])
    expect(partidas).toEqual([])
    expect(errores).toEqual({
      0: { descripcion: 'Describa la partida.' },
      1: { precio_unitario: 'Escriba un número, por ejemplo 482.10.' },
    })
  })

  it('convierte una partida del contrato en fila editable', () => {
    expect(aFila({ descripcion: 'Compresor', importe: '4721.00' })).toEqual(
      fila({ descripcion: 'Compresor', importe: '4721.00' }),
    )
  })
})
