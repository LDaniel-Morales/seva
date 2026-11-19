import { beforeEach, describe, expect, it, vi } from 'vitest'
import { flushPromises, mount } from '@vue/test-utils'

import * as pdf from '@/utils/pdf'
import MarcoLegalView from '../MarcoLegalView.vue'

vi.mock('@/utils/pdf', () => ({ RUTA_LEY: '/ley/ley-aduanera.pdf', cargarPdf: vi.fn() }))

function documentoFalso(numPages = 120) {
  const render = vi.fn(() => ({ promise: Promise.resolve(), cancel: vi.fn() }))
  const getPage = vi.fn(async () => ({
    getViewport: ({ scale }) => ({ width: 600 * scale, height: 800 * scale }),
    render,
  }))
  return { numPages, getPage, render }
}

const boton = (wrapper, texto) => wrapper.findAll('button').find((b) => b.text() === texto)

describe('MarcoLegalView', () => {
  beforeEach(() => {
    vi.resetAllMocks()
    HTMLCanvasElement.prototype.getContext = vi.fn(() => ({}))
  })

  it('carga la ley, muestra el total de páginas y ofrece descargarla', async () => {
    const documento = documentoFalso()
    pdf.cargarPdf.mockResolvedValue(documento)

    const wrapper = mount(MarcoLegalView)
    expect(wrapper.text()).toContain('Cargando la Ley Aduanera…')
    await flushPromises()

    expect(pdf.cargarPdf).toHaveBeenCalledWith('/ley/ley-aduanera.pdf')
    expect(wrapper.find('.ley__total').text()).toBe('de 120')
    expect(documento.getPage).toHaveBeenCalledWith(1)
    expect(wrapper.find('a.descargar').attributes('href')).toBe('/ley/ley-aduanera.pdf')
  })

  it('cambia de página sin salirse del documento', async () => {
    const documento = documentoFalso(3)
    pdf.cargarPdf.mockResolvedValue(documento)
    const wrapper = mount(MarcoLegalView)
    await flushPromises()

    expect(boton(wrapper, 'Anterior').attributes('disabled')).toBeDefined()
    await boton(wrapper, 'Siguiente').trigger('click')
    await flushPromises()
    expect(documento.getPage).toHaveBeenLastCalledWith(2)

    await wrapper.find('.ley__pagina input').setValue('99')
    await wrapper.find('.ley__pagina input').trigger('change')
    await flushPromises()
    expect(documento.getPage).toHaveBeenLastCalledWith(3)
    expect(boton(wrapper, 'Siguiente').attributes('disabled')).toBeDefined()
  })

  it('acerca, aleja y ajusta el zoom', async () => {
    pdf.cargarPdf.mockResolvedValue(documentoFalso())
    const wrapper = mount(MarcoLegalView)
    await flushPromises()

    await wrapper.find('[aria-label="Acercar"]').trigger('click')
    expect(wrapper.find('.ley__zoom').text()).toBe('115 %')
    await wrapper.find('[aria-label="Alejar"]').trigger('click')
    await wrapper.find('[aria-label="Alejar"]').trigger('click')
    expect(wrapper.find('.ley__zoom').text()).toBe('85 %')
    await boton(wrapper, 'Ajustar').trigger('click')
    expect(wrapper.find('.ley__zoom').text()).toBe('100 %')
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
