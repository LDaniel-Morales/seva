// Índice y búsqueda en el texto de la Ley Aduanera (Marco legal).

export const ARTICULOS_CLAVE = [
  [64, 'Valor de transacción'],
  [65, 'Incrementables'],
  [66, 'No integrables'],
  [67, 'Supuestos para aplicar el art. 64'],
  [68, 'Vinculación'],
  [71, 'Orden de los métodos'],
  [72, 'Mercancías idénticas'],
  [73, 'Mercancías similares'],
  [74, 'Precio unitario de venta'],
  [77, 'Valor reconstruido'],
  [78, 'Último recurso'],
]

export function sinAcentos(texto) {
  return texto.normalize('NFD').replace(/[̀-ͯ]/g, '')
}

// Página donde empieza cada artículo. El encabezado es "ARTICULO 64." en mayúsculas;
// las menciones dentro del texto ("artículo 64 de esta Ley") no cuentan.
export function indexarArticulos(textos) {
  const indice = {}
  const recorrer = (patron) =>
    textos.forEach((texto, i) => {
      for (const coincidencia of texto.matchAll(patron)) {
        const numero = Number(coincidencia[1])
        if (!indice[numero]) indice[numero] = i + 1
      }
    })
  recorrer(/ARTICULO\s+(\d+)\s*[oº]?\s*[.\-–]/g)
  if (!Object.keys(indice).length) recorrer(/Articulo\s+(\d+)\s*[oº]?\s*[.\-–]/gi)
  return indice
}

// "64", "art. 64" o "artículo 64" saltan al artículo; cualquier otro texto se busca
// en todas las páginas sin distinguir acentos ni mayúsculas.
export function buscarEnLey(consulta, textos, indice) {
  const q = consulta.trim()
  if (!q) return { pagina: null, resultados: null }

  const numero = sinAcentos(q).match(/^(?:art\.?|articulo)?\s*(\d+)$/i)
  if (numero && indice[Number(numero[1])]) {
    return { pagina: indice[Number(numero[1])], resultados: null }
  }

  const buscado = sinAcentos(q).toLowerCase()
  const resultados = []
  textos.forEach((texto, i) => {
    const posicion = texto.toLowerCase().indexOf(buscado)
    if (posicion >= 0) {
      resultados.push({
        pagina: i + 1,
        fragmento: texto.slice(Math.max(0, posicion - 50), posicion + buscado.length + 70).trim(),
      })
    }
  })
  return { pagina: resultados[0]?.pagina ?? null, resultados }
}

// Último artículo que empieza en la página actual o antes.
export function articuloEnCurso(indice, pagina) {
  let actual = null
  for (const [articulo, inicio] of Object.entries(indice)) {
    const numero = Number(articulo)
    if (inicio > pagina) continue
    if (
      actual === null ||
      inicio > indice[actual] ||
      (inicio === indice[actual] && numero > actual)
    ) {
      actual = numero
    }
  }
  return actual
}

// Número del primer artículo de la Ley Aduanera citado ("Art. 67 fr. IV LA" → 67).
// Las citas de otras leyes (CFF, Acuerdo de la OMC) no se abren en Marco legal.
export function articuloDeLey(cita) {
  for (const parte of String(cita ?? '').split(';')) {
    const coincidencia = parte.match(/Arts?\.\s*(\d+)\b.*\bLA\b/)
    if (coincidencia) return Number(coincidencia[1])
  }
  return null
}
