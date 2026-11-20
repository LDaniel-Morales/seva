import { multiplicarMontos, normalizarMonto, sumarMontos } from './montos'

// Partidas de la factura (contrato 1.1, `factura.partidas`). Se capturan a mano o llegan de
// FacturIA; en ambos casos se pueden corregir. Los montos se manejan como texto exacto.

export const CAMPOS_MONTO = ['cantidad', 'precio_unitario', 'importe']

export function filaVacia() {
  return { descripcion: '', cantidad: '', precio_unitario: '', importe: '', origen: '' }
}

// Partida del contrato → fila editable.
export function aFila(partida) {
  const fila = filaVacia()
  for (const campo of Object.keys(fila)) fila[campo] = partida?.[campo] ?? ''
  return fila
}

const estaVacia = (fila) => Object.values(fila).every((v) => !String(v).trim())

// Importe de la fila: el capturado o, si falta, cantidad × precio unitario.
export function importeDe(fila) {
  const importe = normalizarMonto(fila.importe)
  if (importe !== null) return importe
  const cantidad = normalizarMonto(fila.cantidad)
  const precio = normalizarMonto(fila.precio_unitario)
  return cantidad !== null && precio !== null ? multiplicarMontos(cantidad, precio) : null
}

// Suma de los importes conocidos; null si ninguna fila tiene importe.
export function sumaPartidas(filas) {
  const importes = filas.map(importeDe).filter((i) => i !== null)
  return importes.length ? sumarMontos(importes) : null
}

// Valida las filas y las convierte al contrato. Las filas vacías se ignoran.
// errores: { [índice]: { campo: mensaje } }
export function prepararPartidas(filas) {
  const partidas = []
  const errores = {}
  filas.forEach((fila, i) => {
    if (estaVacia(fila)) return
    const e = {}
    const partida = {}
    if (!fila.descripcion.trim()) e.descripcion = 'Describa la partida.'
    else partida.descripcion = fila.descripcion.trim()
    for (const campo of CAMPOS_MONTO) {
      if (!String(fila[campo]).trim()) continue
      const monto = normalizarMonto(fila[campo])
      if (monto === null) e[campo] = 'Escriba un número, por ejemplo 482.10.'
      else partida[campo] = monto
    }
    if (!partida.importe && !e.cantidad && !e.precio_unitario) {
      const calculado = importeDe(fila)
      if (calculado !== null) partida.importe = calculado
    }
    if (fila.origen.trim()) partida.origen = fila.origen.trim()
    if (Object.keys(e).length) errores[i] = e
    else partidas.push(partida)
  })
  return { partidas, errores }
}
