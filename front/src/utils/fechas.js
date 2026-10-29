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
