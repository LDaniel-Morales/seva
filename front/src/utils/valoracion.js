import { formatearMonto } from './montos'

// Las fechas del contrato son "AAAA-MM-DD": se muestran sin pasar por la zona horaria.
export function fechaDelContrato(texto) {
  if (!texto) return null
  const [anio, mes, dia] = String(texto).split('-')
  return `${dia}/${mes}/${anio}`
}

// "Datos de la operación" de una valoración (detalle y dictamen). Lo que falta se muestra "—".
export function datosDeOperacion(analisis) {
  const entrada = analisis?.entrada ?? {}
  const o = entrada.operacion ?? {}
  const f = entrada.factura ?? {}
  const tipoCambio = entrada.respuestas?.tipo_cambio
  const origen = f.origen_preferencial_declarado
  return [
    { clave: 'RFC del importador', valor: o.rfc_importador, mono: true },
    { clave: 'Fracción arancelaria', valor: o.fraccion_arancelaria, mono: true },
    { clave: 'Mercancía', valor: o.descripcion_mercancia },
    {
      clave: 'Precio pagado',
      valor: f.precio_total && `${formatearMonto(f.precio_total)} ${f.moneda}`,
      mono: true,
    },
    { clave: 'Incoterm', valor: f.incoterm, mono: true },
    { clave: 'Fecha de entrada', valor: fechaDelContrato(o.fecha_entrada), mono: true },
    { clave: 'Tipo de cambio', valor: tipoCambio && formatearMonto(tipoCambio, 4), mono: true },
    { clave: 'Fecha de la factura', valor: fechaDelContrato(f.fecha_factura), mono: true },
    {
      clave: 'Embalaje facturado',
      valor: f.embalaje_en_factura && formatearMonto(f.embalaje_en_factura),
      mono: true,
    },
    { clave: 'Origen preferencial', valor: origen == null ? null : origen ? 'Sí' : 'No' },
    { clave: 'Partidas', valor: f.partidas?.length ? String(f.partidas.length) : null, mono: true },
    { clave: 'Versión de la base', valor: analisis?.version_base, mono: true },
  ].map((dato) => ({ ...dato, valor: dato.valor || '—' }))
}

// Métodos descartados y notas del motor, en una sola lista.
export function notasDelCaso(resultado) {
  return [
    ...(resultado?.metodos_descartados ?? []).map((d) => ({
      texto: `Método ${d.metodo} descartado. ${d.motivo}`,
      fundamento: d.fundamento,
    })),
    ...(resultado?.notas ?? []),
  ]
}
