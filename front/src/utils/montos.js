// Los montos viajan a la API como texto exacto ("4821.00"); nunca como número de JavaScript.

const MONTO = /^\d+(\.\d+)?$/

// Acepta separadores de miles ("4,821.00") y espacios; devuelve el texto limpio o null.
export function normalizarMonto(texto) {
  const limpio = String(texto ?? '')
    .trim()
    .replace(/[,\s]/g, '')
  return MONTO.test(limpio) ? limpio : null
}

export function esPositivo(monto) {
  return monto !== null && /[1-9]/.test(monto)
}

// Solo para mostrar: redondea el texto (mitad hacia arriba) sin pasar por números de punto
// flotante; el valor exacto sigue siendo el texto que devuelve la API.
export function formatearMonto(texto, decimales = 2) {
  if (texto === null || texto === undefined || texto === '') return '—'
  const negativo = String(texto).startsWith('-')
  const [entero, fraccion = ''] = String(texto).replace('-', '').split('.')
  const relleno = fraccion.padEnd(decimales + 1, '0')
  let digitos = BigInt(entero + relleno.slice(0, decimales))
  if (Number(relleno[decimales]) >= 5) digitos += 1n
  const cifras = digitos.toString().padStart(decimales + 1, '0')
  const parteEntera = decimales ? cifras.slice(0, -decimales) : cifras
  const conMiles = parteEntera.replace(/\B(?=(\d{3})+(?!\d))/g, ',')
  const resultado = decimales ? `${conMiles}.${cifras.slice(-decimales)}` : conMiles
  return negativo ? `-${resultado}` : resultado
}
