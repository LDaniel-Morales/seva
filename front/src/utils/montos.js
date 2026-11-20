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

// Aritmética exacta sobre montos en texto (BigInt con escala decimal).
function aEscala(texto) {
  const [entero, fraccion = ''] = String(texto).split('.')
  return { digitos: BigInt(entero + fraccion), escala: fraccion.length }
}

function aTexto(digitos, escala) {
  const cifras = digitos.toString().padStart(escala + 1, '0')
  return escala ? `${cifras.slice(0, -escala)}.${cifras.slice(-escala)}` : cifras
}

export function multiplicarMontos(a, b) {
  const x = aEscala(a)
  const y = aEscala(b)
  return aTexto(x.digitos * y.digitos, x.escala + y.escala)
}

export function sumarMontos(montos) {
  const partes = montos.map(aEscala)
  const escala = Math.max(0, ...partes.map((p) => p.escala))
  const total = partes.reduce((suma, p) => suma + p.digitos * 10n ** BigInt(escala - p.escala), 0n)
  return aTexto(total, escala)
}

// Compara el valor, no el texto: "4821" y "4821.00" son iguales.
export function mismoMonto(a, b) {
  const x = aEscala(a)
  const y = aEscala(b)
  const escala = Math.max(x.escala, y.escala)
  return (
    x.digitos * 10n ** BigInt(escala - x.escala) === y.digitos * 10n ** BigInt(escala - y.escala)
  )
}
