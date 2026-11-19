import { describe, it, expect, beforeEach, afterEach, vi } from 'vitest'
import { mount } from '@vue/test-utils'
import { createPinia, setActivePinia } from 'pinia'
import { nextTick } from 'vue'

import BaseDialog from '../BaseDialog.vue'
import BaseDrawer from '../BaseDrawer.vue'
import BaseTabs from '../BaseTabs.vue'
import BaseToast from '../BaseToast.vue'
import DataTable from '../DataTable.vue'
import { DURACION_AVISO_MS, useAvisosStore } from '@/stores/avisos'

const conCuerpo = { attachTo: document.body }

describe('BaseDialog', () => {
  let wrapper
  afterEach(() => wrapper?.unmount())

  it('muestra título, texto y acción; confirma y cancela', async () => {
    wrapper = mount(BaseDialog, {
      ...conCuerpo,
      props: {
        abierto: true,
        titulo: 'Desactivar usuario',
        texto: 'Ya no podrá iniciar sesión.',
        accion: 'Desactivar',
        peligro: true,
      },
    })
    await nextTick()
    const caja = document.body.querySelector('[role="alertdialog"]')

    expect(caja.textContent).toContain('Desactivar usuario')
    expect(caja.textContent).toContain('Ya no podrá iniciar sesión.')
    expect(caja.querySelector('.boton--peligro').textContent.trim()).toBe('Desactivar')

    caja.querySelector('.boton--peligro').click()
    caja.querySelector('.boton--fantasma').click()

    expect(wrapper.emitted('confirmar')).toHaveLength(1)
    expect(wrapper.emitted('cancelar')).toHaveLength(1)
  })

  it('enfoca el primer botón y cancela con Esc', async () => {
    wrapper = mount(BaseDialog, {
      ...conCuerpo,
      props: { abierto: true, titulo: '¿Desea cerrar sesión?', accion: 'Cerrar sesión' },
    })
    await nextTick()
    await nextTick()

    expect(document.activeElement.textContent.trim()).toBe('Cancelar')

    document.dispatchEvent(new KeyboardEvent('keydown', { key: 'Escape' }))

    expect(wrapper.emitted('cancelar')).toHaveLength(1)
  })

  it('no muestra nada cerrado', () => {
    wrapper = mount(BaseDialog, {
      ...conCuerpo,
      props: { abierto: false, titulo: 'X', accion: 'Y' },
    })

    expect(document.body.querySelector('[role="alertdialog"]')).toBeNull()
  })
})

describe('BaseDrawer', () => {
  it('muestra el título y emite cerrar con el botón', async () => {
    const wrapper = mount(BaseDrawer, {
      ...conCuerpo,
      props: { abierto: true, titulo: 'Nuevo usuario' },
      slots: { default: '<p>Formulario</p>', pie: '<button>Crear usuario</button>' },
    })
    await nextTick()
    const panel = document.body.querySelector('[role="dialog"]')

    expect(panel.textContent).toContain('Nuevo usuario')
    expect(panel.textContent).toContain('Formulario')

    panel.querySelector('[aria-label="Cerrar"]').click()

    expect(wrapper.emitted('cerrar')).toHaveLength(1)
    wrapper.unmount()
  })
})

describe('BaseTabs', () => {
  const pestanas = [
    { id: 'resumen', texto: 'Resumen' },
    { id: 'respuestas', texto: 'Respuestas' },
    { id: 'calculo', texto: 'Cálculo' },
  ]

  function montar() {
    const wrapper = mount(BaseTabs, {
      ...conCuerpo,
      props: {
        pestanas,
        etiqueta: 'Secciones del detalle',
        modelValue: 'resumen',
        'onUpdate:modelValue': (v) => wrapper.setProps({ modelValue: v }),
      },
      slots: { default: '<template #default="{ activa }">Panel {{ activa }}</template>' },
    })
    return wrapper
  }

  it('marca la pestaña activa y muestra su panel', () => {
    const wrapper = montar()
    const activa = wrapper.find('[aria-selected="true"]')

    expect(activa.text()).toBe('Resumen')
    expect(wrapper.find('[role="tabpanel"]').text()).toBe('Panel resumen')
    wrapper.unmount()
  })

  it('cambia con clic y con las flechas', async () => {
    const wrapper = montar()

    await wrapper.findAll('[role="tab"]')[2].trigger('click')
    expect(wrapper.props('modelValue')).toBe('calculo')

    await wrapper.findAll('[role="tab"]')[2].trigger('keydown', { key: 'ArrowRight' })
    expect(wrapper.props('modelValue')).toBe('resumen')

    await wrapper.findAll('[role="tab"]')[0].trigger('keydown', { key: 'ArrowLeft' })
    expect(wrapper.props('modelValue')).toBe('calculo')
    wrapper.unmount()
  })
})

describe('DataTable', () => {
  const columnas = [
    { clave: 'folio', texto: 'Folio', mono: true },
    { clave: 'estado', texto: 'Estado' },
  ]
  const filas = [
    { id: 1, folio: 'SEVA-2026-0001', estado: 'Concluida' },
    { id: 2, folio: 'SEVA-2026-0002', estado: 'Borrador' },
  ]

  it('muestra encabezados, filas y celdas personalizadas', () => {
    const wrapper = mount(DataTable, {
      props: { columnas, filas, etiqueta: 'Mis valoraciones' },
      slots: {
        'celda-estado': '<template #celda-estado="{ valor }"><b>{{ valor }}</b></template>',
      },
    })

    expect(wrapper.findAll('th').map((th) => th.text())).toEqual(['Folio', 'Estado'])
    expect(wrapper.findAll('tbody tr')).toHaveLength(2)
    expect(wrapper.find('td.mono').text()).toBe('SEVA-2026-0001')
    expect(wrapper.find('tbody b').text()).toBe('Concluida')
  })

  it('emite la fila seleccionada con clic y con Enter', async () => {
    const wrapper = mount(DataTable, {
      props: { columnas, filas, etiqueta: 'Mis valoraciones', clicable: true },
    })
    const [primera, segunda] = wrapper.findAll('tbody tr')

    await primera.trigger('click')
    await segunda.trigger('keydown', { key: 'Enter' })

    expect(wrapper.emitted('seleccionar')).toEqual([[filas[0]], [filas[1]]])
  })

  it('muestra el estado vacío', () => {
    const wrapper = mount(DataTable, {
      props: { columnas, filas: [], etiqueta: 'Mis valoraciones', vacio: 'Sin valoraciones' },
    })

    expect(wrapper.find('table').exists()).toBe(false)
    expect(wrapper.text()).toBe('Sin valoraciones')
  })
})

describe('BaseToast', () => {
  beforeEach(() => {
    setActivePinia(createPinia())
    vi.useFakeTimers()
  })
  afterEach(() => vi.useRealTimers())

  it('muestra el aviso y lo oculta al terminar su duración', async () => {
    const wrapper = mount(BaseToast)
    const avisos = useAvisosStore()

    avisos.mostrar('Usuario jramirez creado')
    await nextTick()
    expect(wrapper.text()).toBe('Usuario jramirez creado')

    vi.advanceTimersByTime(DURACION_AVISO_MS)
    await nextTick()
    expect(wrapper.text()).toBe('')
  })
})
