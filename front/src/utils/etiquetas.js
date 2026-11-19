// Textos de la interfaz para los valores del catálogo de hechos y del resultado del motor.

export const MONEDAS = [
  { valor: 'MXN', texto: 'MXN · Peso mexicano' },
  { valor: 'USD', texto: 'USD · Dólar estadounidense' },
  { valor: 'EUR', texto: 'EUR · Euro' },
  { valor: 'otra', texto: 'Otra moneda' },
]

export const INCOTERMS = [
  'EXW',
  'FCA',
  'FAS',
  'FOB',
  'CFR',
  'CPT',
  'CIF',
  'CIP',
  'DAP',
  'DPU',
  'DDP',
].map((valor) => ({ valor, texto: valor }))

export const METODOS = {
  1: 'Valor de transacción',
  2: 'Valor de transacción de mercancías idénticas',
  3: 'Valor de transacción de mercancías similares',
  4: 'Valor deductivo',
  5: 'Valor reconstruido',
  6: 'Último recurso',
}

// Fundamento del método sugerido, como lo muestra el resultado.
export const FUNDAMENTO_METODO = {
  1: 'Arts. 64, 65, 66 y 56 LA',
  2: 'Art. 72 LA',
  3: 'Art. 73 LA',
  4: 'Arts. 74 y 75 LA',
  5: 'Art. 77 LA',
  6: 'Art. 78 LA',
}

// "Art. 67 fr. I LA; Art. 1.1 a) Acuerdo OMC" → "Art. 67 fr. I LA" (la cita nacional).
export function citaCorta(fundamento) {
  return String(fundamento ?? '')
    .split(';')[0]
    .trim()
}

export const CAPAS = {
  C1: 'Capa 1 • Aplicabilidad',
  CM: 'Cascada de métodos',
  C2: 'Capa 2 • Cálculo',
}

// Opciones de los hechos con dominio (enum y lista) que se preguntan al usuario.
export const OPCIONES = {
  restriccion_tipo: {
    ley: 'Impuesta por la ley o la autoridad',
    zona: 'Solo limita la zona geográfica de reventa',
    no_sustancial: 'No afecta sustancialmente el valor',
    otra: 'Otra',
  },
  vinculacion_supuestos: {
    1: 'Una ocupa cargos de dirección en la empresa de la otra',
    2: 'Están legalmente reconocidas como socias de negocios',
    3: 'Hay relación de patrón y trabajador',
    4: 'Una posee el 5 % o más de las acciones con voto de ambas',
    5: 'Una controla a la otra, directa o indirectamente',
    6: 'Ambas son controladas por un tercero',
    7: 'Juntas controlan a un tercero',
    8: 'Son de la misma familia',
  },
}

export function opcionesDe(hecho, dominio) {
  const textos = OPCIONES[hecho] ?? {}
  return dominio.map((valor) => ({ valor, texto: textos[valor] ?? String(valor) }))
}

export const ESTADOS = {
  borrador: 'Borrador',
  completo: 'Concluida',
}

export const ROLES = {
  admin: 'Administrador',
  aduanero: 'Agente de aduana',
}
