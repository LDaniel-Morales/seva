import { solicitar } from './cliente'

// Contrato 1.1: datos de la operación, factura y respuestas (el tipo de cambio del paso 1).
export function crearAnalisis({ operacion, factura, respuestas = {} }) {
  return solicitar('/analisis', {
    metodo: 'POST',
    cuerpo: { version_contrato: '1.1', operacion, factura, respuestas },
  })
}

export function obtenerAnalisis(id) {
  return solicitar(`/analisis/${id}`)
}

export function responderAnalisis(id, respuestas) {
  return solicitar(`/analisis/${id}`, { metodo: 'PATCH', cuerpo: { respuestas } })
}

// "Guardar valoración": la deja concluida; después ya no se puede modificar.
export function concluirAnalisis(id) {
  return solicitar(`/analisis/${id}/concluir`, { metodo: 'POST' })
}

// filtros: { pagina, tamano, desde, hasta, metodo, estado, usuario_id }; se omiten los vacíos.
export function listarAnalisis(filtros = {}) {
  const parametros = new URLSearchParams(
    Object.entries(filtros).filter(([, valor]) => valor !== '' && valor != null),
  )
  const consulta = parametros.toString()
  return solicitar(`/analisis${consulta ? `?${consulta}` : ''}`)
}

// Bitácora de la valoración (solo admin): [{ creado_en, quien, que, como }].
export function obtenerBitacora(id) {
  return solicitar(`/analisis/${id}/bitacora`)
}
