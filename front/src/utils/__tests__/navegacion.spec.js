import { describe, expect, it } from 'vitest'

import { inicioPara, menuPara } from '../navegacion'

const textos = (enlaces) => enlaces.map((enlace) => enlace.texto)

describe('menuPara', () => {
  it('el agente ve su trabajo: inicio, nueva valoración y sus valoraciones', () => {
    expect(textos(menuPara('aduanero').principal)).toEqual([
      'Inicio',
      'Nueva valoración',
      'Mis valoraciones',
    ])
  })

  it('el admin ve el historial general y los usuarios', () => {
    expect(textos(menuPara('admin').principal)).toEqual([
      'Inicio',
      'Historial general',
      'Usuarios',
      'Nueva valoración',
    ])
  })

  it('la sección Consulta solo muestra las rutas que existen', () => {
    expect(textos(menuPara('admin', () => false).consulta)).toEqual([])
    expect(textos(menuPara('admin', (nombre) => nombre === 'marco-legal').consulta)).toEqual([
      'Marco legal',
    ])
  })
})

describe('inicioPara', () => {
  it('el admin llega al historial general y el agente al inicio', () => {
    expect(inicioPara('admin')).toEqual({ name: 'historial' })
    expect(inicioPara('aduanero')).toEqual({ name: 'inicio' })
  })
})
