// La API entrega fechas en UTC (ISO 8601); se muestran en la zona horaria del navegador.
const FORMATO = new Intl.DateTimeFormat('es-MX', {
  day: 'numeric',
  month: 'short',
  year: 'numeric',
  hour: '2-digit',
  minute: '2-digit',
})

export function formatearFecha(iso) {
  return iso ? FORMATO.format(new Date(iso)) : '—'
}

// Fecha corta de las tablas, como el prototipo: "15/10/2026".
const FORMATO_CORTO = new Intl.DateTimeFormat('es-MX', {
  day: '2-digit',
  month: '2-digit',
  year: 'numeric',
})

export function formatearFechaCorta(iso) {
  return iso ? FORMATO_CORTO.format(new Date(iso)) : '—'
}
