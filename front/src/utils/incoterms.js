// Qué incluye el precio según el Incoterm y qué gastos de transporte se suman (art. 65 fr. I).
// Solo es texto de apoyo: qué se suma realmente lo decide la base de conocimiento.
// Grupo D se trata como CIF (supuesto SP-02).
export const GRUPOS_INCOTERM = [
  {
    incoterms: ['EXW'],
    incluye: 'nada: la mercancía se recoge en la bodega del vendedor',
    sumar: 'se suman carga, flete en origen, flete internacional, seguro y gastos conexos',
  },
  {
    incoterms: ['FCA', 'FAS', 'FOB'],
    incluye: 'la entrega al transportista o a bordo en origen',
    sumar: 'se suman flete internacional, seguro y gastos conexos',
  },
  {
    incoterms: ['CFR', 'CPT'],
    incluye: 'el flete hasta el destino',
    sumar: 'se suma el seguro',
  },
  {
    incoterms: ['CIF', 'CIP'],
    incluye: 'el flete y el seguro hasta el destino',
    sumar: 'normalmente no se suma transporte',
  },
  {
    incoterms: ['DAP', 'DPU', 'DDP'],
    incluye: 'la entrega en México; se trata como CIF',
    sumar: 'no se suma transporte',
  },
]

export function grupoIncoterm(incoterm) {
  return GRUPOS_INCOTERM.find((grupo) => grupo.incoterms.includes(incoterm)) ?? null
}

// Una línea para la ayuda del campo: "El precio incluye …; se suman …".
export function resumenIncoterm(incoterm) {
  const grupo = grupoIncoterm(incoterm)
  return grupo ? `El precio incluye ${grupo.incluye}; ${grupo.sumar}.` : ''
}
