import { describe, expect, it } from 'vitest'

import { construirRecorrido, hechosDelRecorrido, rutaDe } from '../recorrido'

const elementosDe = (recorrido, grupo = 0) =>
  recorrido.grupos[grupo].elementos.map((e) => [e.id, e.estado, e.respuesta])

describe('construirRecorrido', () => {
  it('al empezar, F0 es la pregunta actual y F5 no aparece', () => {
    const recorrido = construirRecorrido({
      pendientes: ['hay_compraventa', 'restriccion_existe'],
      actual: 'hay_compraventa',
    })

    expect(elementosDe(recorrido)).toEqual([
      ['F0', 'actual', ''],
      ['F1', 'pendiente', ''],
      ['F2', 'futuro', ''],
      ['F3', 'futuro', ''],
      ['F4', 'futuro', ''],
    ])
    expect(recorrido.grupos).toHaveLength(1)
    expect(recorrido.ubicacion.posicion).toBe(1)
    expect(rutaDe(recorrido.ubicacion.elemento, recorrido.ubicacion.grupo)).toBe(
      'Método 1, Valor de transacción / Filtro F0',
    )
  })

  it('muestra las respuestas y marca el filtro que descartó el método 1', () => {
    const recorrido = construirRecorrido({
      respuestas: { hay_compraventa: true, restriccion_existe: true, restriccion_tipo: 'otra' },
      pendientes: ['hay_identicas_aceptadas'],
      actual: 'hay_identicas_aceptadas',
      descartes: [{ metodo: 1, regla: 'C1-F1-02' }],
    })

    const [f0, f1] = recorrido.grupos[0].elementos
    expect([f0.respuesta, f0.descarta]).toEqual(['Sí', false])
    expect([f1.respuesta, f1.descarta]).toEqual(['Sí', true])
    expect(recorrido.grupos[1].etiqueta).toBe('Métodos 2 a 6')
    expect(rutaDe(recorrido.ubicacion.elemento, recorrido.ubicacion.grupo)).toBe(
      'Métodos 2 a 6 / Método 2',
    )
  })

  it('F5 aparece cuando se pregunta si la vinculación influyó', () => {
    const recorrido = construirRecorrido({
      respuestas: { vinculacion_supuestos: [2, 5] },
      pendientes: ['vinculacion_influyo'],
      actual: 'vinculacion_influyo',
    })

    const ids = recorrido.grupos[0].elementos.map((e) => e.id)
    expect(ids).toContain('F5')
    expect(recorrido.grupos[0].elementos.find((e) => e.id === 'F4').respuesta).toBe('Sí, 2')
    expect(recorrido.ubicacion.posicion).toBe(6)
  })

  it('sin descarte del método 1 no muestra la cascada', () => {
    const recorrido = construirRecorrido({ respuestas: { hay_compraventa: true } })

    expect(recorrido.grupos.map((g) => g.id)).toEqual(['M1'])
    expect(recorrido.ubicacion).toBeNull()
  })
})

describe('hechosDelRecorrido', () => {
  it('conserva el orden de las respuestas y omite la Capa 2', () => {
    expect(
      hechosDelRecorrido({ hay_compraventa: true, tipo_cambio: '21', restriccion_existe: false }),
    ).toEqual(['hay_compraventa', 'restriccion_existe'])
  })
})
