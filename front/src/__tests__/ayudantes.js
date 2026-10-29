// Ayudantes de prueba para ubicar controles por su etiqueta visible, como lo haría el usuario.

export function campo(wrapper, etiqueta) {
  const label = wrapper.findAll('label').find((l) => l.text().startsWith(etiqueta))
  if (!label) throw new Error(`No hay un campo con la etiqueta "${etiqueta}"`)
  return wrapper.find(`#${CSS.escape(label.attributes('for'))}`)
}

export function grupo(wrapper, etiqueta) {
  const fieldset = wrapper.findAll('fieldset').find((f) => f.find('legend').text() === etiqueta)
  if (!fieldset) throw new Error(`No hay un grupo con la etiqueta "${etiqueta}"`)
  return fieldset
}

export async function elegir(wrapper, etiqueta, textoOpcion) {
  const opcion = grupo(wrapper, etiqueta)
    .findAll('label')
    .find((l) => l.text() === textoOpcion)
  await opcion.find('input').setValue(true)
}
