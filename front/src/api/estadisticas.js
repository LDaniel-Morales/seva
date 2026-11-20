import { solicitar } from './cliente'

export function obtenerResumen() {
  return solicitar('/estadisticas/resumen')
}

export function obtenerVersionBase() {
  return solicitar('/conocimiento/version')
}
