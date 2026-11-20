import { describe, expect, it } from 'vitest'

import { articuloDeLey, articuloEnCurso, buscarEnLey, indexarArticulos, sinAcentos } from '../ley'

const textos = [
  'LEY ADUANERA Ultima Reforma DOF',
  'ARTICULO 64. La base gravable del impuesto general de importacion es el valor en aduana. ARTICULO 65. El valor de transaccion...',
  'conforme al articulo 64 de esta Ley. ARTICULO 66. El valor de transaccion no comprendera...',
  'ARTICULO 68. Se considera que existe vinculacion entre personas...',
]

describe('ley', () => {
  it('quita acentos', () => {
    expect(sinAcentos('Vinculación Artículo')).toBe('Vinculacion Articulo')
  })

  it('indexa la página donde empieza cada artículo y no cuenta las menciones', () => {
    expect(indexarArticulos(textos)).toEqual({ 64: 2, 65: 2, 66: 3, 68: 4 })
  })

  it('usa encabezados en minúsculas si no hay ninguno en mayúsculas', () => {
    expect(indexarArticulos(['', 'Articulo 71.- Cuando la base…'])).toEqual({ 71: 2 })
  })

  it('salta al artículo con "64", "art. 64" o "artículo 64"', () => {
    const indice = indexarArticulos(textos)
    for (const consulta of ['64', 'art. 64', 'Artículo 68']) {
      expect(buscarEnLey(consulta, textos, indice).resultados).toBeNull()
    }
    expect(buscarEnLey('artículo 68', textos, indice).pagina).toBe(4)
  })

  it('busca texto sin distinguir acentos y devuelve un fragmento por página', () => {
    const { pagina, resultados } = buscarEnLey('Vinculación', textos, indexarArticulos(textos))
    expect(pagina).toBe(4)
    expect(resultados).toHaveLength(1)
    expect(resultados[0].fragmento).toContain('vinculacion entre personas')
  })

  it('informa cuando no hay coincidencias y limpia con una consulta vacía', () => {
    expect(buscarEnLey('arancel cero', textos, {})).toEqual({ pagina: null, resultados: [] })
    expect(buscarEnLey('   ', textos, {})).toEqual({ pagina: null, resultados: null })
  })

  it('identifica el artículo en curso de una página', () => {
    const indice = indexarArticulos(textos)
    expect(articuloEnCurso(indice, 1)).toBeNull()
    expect(articuloEnCurso(indice, 2)).toBe(65)
    expect(articuloEnCurso(indice, 3)).toBe(66)
  })
})

describe('articuloDeLey', () => {
  it('toma el primer artículo de la Ley Aduanera de la cita', () => {
    expect(articuloDeLey('Art. 67 fr. IV LA')).toBe(67)
    expect(articuloDeLey('Art. 56 LA; Art. 20 CFF')).toBe(56)
    expect(articuloDeLey('Art. 20 CFF; Art. 56 LA')).toBe(56)
    expect(articuloDeLey('Arts. 65 fr. I inciso d) y 66 LA')).toBe(65)
  })

  it('no devuelve nada si la cita no es de la Ley Aduanera', () => {
    expect(articuloDeLey('Art. 20 CFF')).toBeNull()
    expect(articuloDeLey('Art. 1.2 Acuerdo OMC')).toBeNull()
    expect(articuloDeLey(undefined)).toBeNull()
  })
})
