import { solicitar } from './cliente'

export function crearAnalisis(factura, respuestas = {}) {
  return solicitar('/analisis', {
    metodo: 'POST',
    cuerpo: { version_contrato: '1.0', factura, respuestas },
  })
}

export function obtenerAnalisis(id) {
  return solicitar(`/analisis/${id}`)
}

export function responderAnalisis(id, respuestas) {
  return solicitar(`/analisis/${id}`, { metodo: 'PATCH', cuerpo: { respuestas } })
}
