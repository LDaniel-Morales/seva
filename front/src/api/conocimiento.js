import { solicitar } from './cliente'

// Catálogo de preguntas (hechos de usuario) con su ayuda y las reglas que las usan.
// No cambia mientras la app está abierta, así que se pide una sola vez.
let catalogo = null

export function obtenerPreguntas() {
  catalogo ??= solicitar('/conocimiento/preguntas').catch((error) => {
    catalogo = null
    throw error
  })
  return catalogo
}

export function olvidarPreguntas() {
  catalogo = null
}
