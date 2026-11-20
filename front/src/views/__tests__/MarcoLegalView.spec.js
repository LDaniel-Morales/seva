import { beforeEach, describe, expect, it, vi } from 'vitest'
import { flushPromises, mount } from '@vue/test-utils'

import * as pdf from '@/utils/pdf'
import MarcoLegalView from '../MarcoLegalView.vue'

vi.mock('@/utils/pdf', () => ({
  RUTA_LEY: '/ley/ley-aduanera.pdf',
  cargarPdf: vi.fn(),
  extraerTextos: vi.fn(),
}))

function documentoFalso(numPages = 120) {
  const render = vi.fn(() => ({ promise: Promise.resolve(), cancel: vi.fn() }))
  const getPage = vi.fn(async () => ({
    getViewport: ({ scale }) => ({ width: 600 * scale, height: 800 * scale }),
    render,
  }))
  return { numPages, getPage, render }
}

const TEXTOS = [
  'LEY ADUANERA',
  'ARTICULO 64. La base gravable…',
  'ARTICULO 68. Se considera que existe vinculacion entre personas…',
  'Sin encabezados en esta pagina',
]

async function montar({ paginas = 120, textos = TEXTOS, props = {} } = {}) {
  const documento = documentoFalso(paginas)
  pdf.cargarPdf.mockResolvedValue(documento)
  pdf.extraerTextos.mockResolvedValue(textos)
  const wrapper = mount(MarcoLegalView, { props })
  await flushPromises()
  return { wrapper, documento }
}

const clave = (wrapper, numero) =>
  wrapper.findAll('.clave__item').find((b) => b.find('.clave__numero').text() === String(numero))

describe('MarcoLegalView', () => {
  beforeEach(() => {
    vi.resetAllMocks()
    HTMLCanvasElement.prototype.getContext = vi.fn(() => ({}))
  })

  it('carga la ley, muestra el total de páginas y ofrece descargarla', async () => {
    pdf.cargarPdf.mockReturnValue(new Promise(() => {}))
    expect(mount(MarcoLegalView).text()).toContain('Cargando la Ley Aduanera…')

    const { wrapper, documento } = await montar()
    expect(pdf.cargarPdf).toHaveBeenCalledWith('/ley/ley-aduanera.pdf')
    expect(wrapper.find('.ley__total').text()).toBe('120')
    expect(documento.getPage).toHaveBeenCalledWith(1)
    expect(wrapper.find('a.descargar').attributes('href')).toBe('/ley/ley-aduanera.pdf')
  })

  it('cambia de página sin salirse del documento', async () => {
    const { wrapper, documento } = await montar({ paginas: 3 })

    expect(wrapper.find('[aria-label="Página anterior"]').attributes('disabled')).toBeDefined()
    await wrapper.find('[aria-label="Página siguiente"]').trigger('click')
    await flushPromises()
    expect(documento.getPage).toHaveBeenLastCalledWith(2)

    const numero = wrapper.find('[aria-label="Página"]')
    await numero.setValue('99')
    await numero.trigger('change')
    await flushPromises()
    expect(documento.getPage).toHaveBeenLastCalledWith(3)
    expect(wrapper.find('[aria-label="Página siguiente"]').attributes('disabled')).toBeDefined()
  })

  it('acerca, aleja y ajusta el zoom con sus controles', async () => {
    const { wrapper } = await montar()

    await wrapper.find('[aria-label="Acercar"]').trigger('click')
    expect(wrapper.find('.ley__zoom').text()).toBe('115%')
    await wrapper.find('[aria-label="Alejar"]').trigger('click')
    await wrapper.find('[aria-label="Alejar"]').trigger('click')
    expect(wrapper.find('.ley__zoom').text()).toBe('85%')
    await wrapper.find('[aria-label="Ajustar al ancho"]').trigger('click')
    expect(wrapper.find('.ley__zoom').text()).toBe('100%')
  })

  it('lista los artículos clave con su página y salta al elegido', async () => {
    const { wrapper, documento } = await montar()

    expect(clave(wrapper, 64).text()).toContain('p. 2')
    expect(clave(wrapper, 65).attributes('disabled')).toBeDefined()
    await clave(wrapper, 68).trigger('click')
    await flushPromises()

    expect(documento.getPage).toHaveBeenLastCalledWith(3)
    expect(clave(wrapper, 68).classes()).toContain('clave__item--activo')
    expect(wrapper.find('.barra__articulo').text()).toBe('Art. 68')
  })

  it('busca un número de artículo o un texto en la ley', async () => {
    const { wrapper, documento } = await montar()
    const campo = wrapper.find('#buscar-ley')

    await campo.setValue('art. 64')
    await wrapper.find('form').trigger('submit')
    await flushPromises()
    expect(documento.getPage).toHaveBeenLastCalledWith(2)
    expect(wrapper.find('.resultados').exists()).toBe(false)

    await campo.setValue('vinculación')
    await wrapper.find('form').trigger('submit')
    await flushPromises()
    expect(wrapper.find('.resultados__total').text()).toBe('1 página con coincidencias')
    expect(wrapper.find('.resultados__item').text()).toContain('p. 3')
    expect(documento.getPage).toHaveBeenLastCalledWith(3)

    await campo.setValue('arancel cero')
    await wrapper.find('form').trigger('submit')
    expect(wrapper.find('.resultados__total').text()).toBe('Sin coincidencias')
  })

  it('abre el artículo pedido por enlace', async () => {
    const textos = [...TEXTOS.slice(0, 2), 'ARTICULO 67. … ARTICULO 68. … ARTICULO 69. …']
    const { wrapper, documento } = await montar({ textos, props: { articulo: 68 } })
    expect(documento.getPage).toHaveBeenLastCalledWith(3)
    // En la página empiezan 67, 68 y 69: se marca el que se pidió.
    expect(wrapper.find('.barra__articulo').text()).toBe('Art. 68')

    await wrapper.setProps({ articulo: 64 })
    await flushPromises()
    expect(documento.getPage).toHaveBeenLastCalledWith(2)
  })

  it('avisa si no se pudo cargar el PDF', async () => {
    pdf.cargarPdf.mockRejectedValue(new Error('Archivo no encontrado.'))

    const wrapper = mount(MarcoLegalView)
    await flushPromises()

    expect(wrapper.find('[role="alert"]').text()).toBe(
      'No se pudo cargar el PDF. Archivo no encontrado.',
    )
  })
})
