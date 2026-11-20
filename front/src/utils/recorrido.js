import { opcionesDe } from './etiquetas'

// Recorrido del asistente (columna derecha del prototipo): qué filtro o método se está
// contestando y cómo se respondió cada uno. Es solo presentación: el orden y lo que falta
// preguntar lo decide el motor (preguntas pendientes); aquí se agrupan sus hechos.

export const GRUPOS = [
  {
    id: 'M1',
    etiqueta: 'Método 1, Valor de transacción',
    elementos: [
      { id: 'F0', etiqueta: 'Compraventa', hechos: ['hay_compraventa'], regla: 'C1-F0' },
      {
        id: 'F1',
        etiqueta: 'Restricciones',
        hechos: ['restriccion_existe', 'restriccion_tipo'],
        regla: 'C1-F1',
      },
      {
        id: 'F2',
        etiqueta: 'Condiciones',
        hechos: ['condicion_existe', 'condicion_cuantificable'],
        regla: 'C1-F2',
      },
      {
        id: 'F3',
        etiqueta: 'Reversión al vendedor',
        hechos: ['reversion_existe', 'reversion_cuantificable'],
        regla: 'C1-F3',
      },
      { id: 'F4', etiqueta: 'Vinculación', hechos: ['vinculacion_supuestos'], regla: 'C1-F4' },
      {
        id: 'F5',
        etiqueta: 'Influencia en el precio',
        hechos: ['vinculacion_influyo'],
        regla: 'C1-F5',
        // Solo se pregunta si hay vinculación.
        opcional: true,
      },
    ],
  },
  {
    id: 'CM',
    etiqueta: 'Métodos 2 a 6',
    elementos: [
      { id: 'M2', etiqueta: 'Mercancías idénticas', hechos: ['hay_identicas_aceptadas'] },
      { id: 'M3', etiqueta: 'Mercancías similares', hechos: ['hay_similares_aceptadas'] },
      { id: 'INV', etiqueta: 'Orden entre 4 y 5', hechos: ['invertir_4_5'], neutro: true },
      { id: 'M4', etiqueta: 'Deductivo', hechos: ['hay_reventa_mx_90d'] },
      { id: 'M5', etiqueta: 'Reconstruido', hechos: ['costos_productor_disponibles'] },
    ],
  },
]

// Etiqueta de la ruta sobre la pregunta: "Método 1, Valor de transacción / Filtro F0".
export function rutaDe(elemento, grupo) {
  const nombre = elemento.id.startsWith('F')
    ? `Filtro ${elemento.id}`
    : elemento.id === 'INV'
      ? elemento.etiqueta
      : `Método ${elemento.id.slice(1)}`
  return `${grupo.etiqueta} / ${nombre}`
}

function textoRespuesta(valor) {
  if (Array.isArray(valor)) return valor.length ? `Sí, ${valor.length}` : 'No'
  if (valor === true) return 'Sí'
  if (valor === false) return 'No'
  return String(valor)
}

// respuestas: entrada.respuestas · pendientes: hechos que pide el motor ·
// actual: hecho que se muestra · descartes: resultado.metodos_descartados
export function construirRecorrido({
  respuestas = {},
  pendientes = [],
  actual = null,
  descartes = [],
}) {
  const reglasDescarte = descartes.map((descarte) => descarte.regla)
  const cascada = descartes.some((descarte) => descarte.metodo === 1)

  const grupos = GRUPOS.filter((grupo) => grupo.id === 'M1' || cascada).map((grupo) => {
    const elementos = grupo.elementos
      .map((elemento) => {
        const contestados = elemento.hechos.filter((hecho) => hecho in respuestas)
        const pide = elemento.hechos.some((hecho) => pendientes.includes(hecho))
        const esActual = elemento.hechos.includes(actual)
        let estado = 'futuro'
        if (esActual) estado = 'actual'
        else if (pide) estado = 'pendiente'
        else if (contestados.length) estado = 'respondido'
        const principal = respuestas[elemento.hechos[0]]
        const descarta = elemento.regla
          ? reglasDescarte.some((regla) => regla.startsWith(elemento.regla))
          : !elemento.neutro && principal === false
        return {
          ...elemento,
          estado,
          respuesta: contestados.length ? textoRespuesta(principal) : '',
          descarta: estado === 'respondido' && descarta,
          // Para corregir se abre la primera pregunta del filtro.
          hecho: elemento.hechos[0],
        }
      })
      .filter((elemento) => !elemento.opcional || elemento.estado !== 'futuro')
    return { ...grupo, elementos }
  })

  const ubicacion = (() => {
    for (const grupo of grupos) {
      const indice = grupo.elementos.findIndex((elemento) => elemento.estado === 'actual')
      if (indice >= 0) {
        return { grupo, elemento: grupo.elementos[indice], posicion: indice + 1 }
      }
    }
    return null
  })()

  return { grupos, ubicacion }
}

// Hechos de aplicabilidad contestados, en el orden en que se contestaron (para "Pregunta anterior").
export function hechosDelRecorrido(respuestas = {}) {
  const todos = GRUPOS.flatMap((grupo) => grupo.elementos.flatMap((elemento) => elemento.hechos))
  return Object.keys(respuestas).filter((hecho) => todos.includes(hecho))
}

function textoDe(hecho, valor) {
  if (typeof valor === 'string') {
    const opcion = opcionesDe(hecho, [valor])[0]
    return opcion?.texto ?? valor
  }
  return textoRespuesta(valor)
}

// Filas de "Respuestas registradas": cada respuesta de aplicabilidad con su pregunta y su
// artículo (del catálogo), en el orden del recorrido. "descarta" marca la respuesta con la que
// el filtro descartó un método.
export function filasDeRevision({ respuestas = {}, catalogo = {}, descartes = [] }) {
  const { grupos } = construirRecorrido({ respuestas, descartes })
  return grupos.flatMap((grupo) =>
    grupo.elementos.flatMap((elemento) => {
      const contestados = elemento.hechos.filter((hecho) => hecho in respuestas)
      return contestados.map((hecho, i) => ({
        id: elemento.id,
        hecho,
        pregunta: catalogo[hecho]?.texto ?? elemento.etiqueta,
        respuesta: textoDe(hecho, respuestas[hecho]),
        articulo: catalogo[hecho]?.ayuda?.articulo ?? '',
        descarta: elemento.descarta && i === contestados.length - 1,
      }))
    }),
  )
}
