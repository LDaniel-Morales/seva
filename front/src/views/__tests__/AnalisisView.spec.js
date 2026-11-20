import { beforeEach, describe, expect, it, vi } from 'vitest'
import { flushPromises, mount } from '@vue/test-utils'
import { createPinia, setActivePinia } from 'pinia'
import { createMemoryHistory, createRouter } from 'vue-router'

import * as api from '@/api/analisis'
import * as conocimiento from '@/api/conocimiento'
import { ErrorApi } from '@/api/cliente'
import { routes } from '@/router'
import AnalisisView from '../AnalisisView.vue'

vi.mock('@/api/analisis')
vi.mock('@/api/conocimiento')

function pregunta(hecho, capa, tipo = 'bool') {
  return {
    hecho,
    texto: `¿${hecho}?`,
    tipo,
    capa,
    dominio: null,
    fuente: 'usuario',
    fundamento: 'Art. 64 LA',
  }
}

function analisis({ estado = 'borrador', preguntas = [], respuestas = {}, ...resultado } = {}) {
  return {
    id: 7,
    folio: 'SEVA-2026-0007',
    estado,
    entrada: { factura: { incoterm: 'EXW' }, respuestas },
    resultado: {
      estado: preguntas.length ? 'borrador' : 'completo',
      metodo_sugerido: null,
      metodos_descartados: [],
      valor_aduana: null,
      incrementables: [],
      no_integrables: [],
      notas: [],
      traza: [],
      preguntas_pendientes: preguntas,
      version_base: '0.1.1',
      ...resultado,
    },
  }
}

async function montar() {
  const router = createRouter({ history: createMemoryHistory(), routes })
  router.push('/analisis/7')
  await router.isReady()
  const wrapper = mount(AnalisisView, { attachTo: document.body, global: { plugins: [router] } })
  await flushPromises()
  return wrapper
}

describe('AnalisisView', () => {
  beforeEach(() => {
    vi.resetAllMocks()
    setActivePinia(createPinia())
    conocimiento.obtenerPreguntas.mockResolvedValue([
      pregunta('hay_compraventa', 'C1'),
      pregunta('restriccion_existe', 'C1'),
    ])
  })

  const boton = (wrapper, texto) => wrapper.findAll('button').find((b) => b.text() === texto)

  it('muestra una pregunta a la vez con su ruta, artículo y el recorrido', async () => {
    api.obtenerAnalisis.mockResolvedValue(
      analisis({
        preguntas: [pregunta('hay_compraventa', 'C1'), pregunta('restriccion_existe', 'C1')],
      }),
    )

    const wrapper = await montar()

    expect(api.obtenerAnalisis).toHaveBeenCalledWith('7')
    expect(wrapper.text()).toContain('Folio SEVA-2026-0007')
    expect(wrapper.find('.pregunta__ruta').text()).toBe(
      'Método 1, Valor de transacción / Filtro F0',
    )
    expect(wrapper.find('.pregunta__texto').text()).toBe('¿hay_compraventa?')
    expect(wrapper.find('.pregunta__cita').text()).toBe('Art. 64 LA')
    expect(wrapper.find('.pregunta__conteo').text()).toBe('Pregunta 1 de 5')
    expect(wrapper.text()).not.toContain('¿restriccion_existe?')
    const actual = wrapper.find('.recorrido [aria-current="step"]')
    expect(actual.text()).toContain('F0')
    expect(actual.text()).toContain('Pendiente')
  })

  it('responde con Sí y muestra el resultado al completar', async () => {
    api.obtenerAnalisis.mockResolvedValue(
      analisis({ preguntas: [pregunta('hay_compraventa', 'C1')] }),
    )
    api.responderAnalisis.mockResolvedValue(
      analisis({
        metodo_sugerido: 1,
        respuestas: { hay_compraventa: true },
        valor_aduana: {
          moneda: 'EUR',
          moneda_factura: '6071.00',
          tipo_cambio: '21.0000',
          mxn: '127491.000000',
        },
        notas: [{ texto: 'Origen preferencial', regla: 'C2-NOT-01', fundamento: 'Arts. 64 a 66' }],
      }),
    )
    const wrapper = await montar()

    await boton(wrapper, 'Sí').trigger('click')
    await flushPromises()

    expect(api.responderAnalisis).toHaveBeenCalledWith(7, { hay_compraventa: true })
    // Antes del resultado se revisan las respuestas.
    expect(wrapper.find('.revision').text()).toContain('SEVA determina el método 1')
    await boton(wrapper, 'Ver resultado').trigger('click')
    expect(wrapper.find('[aria-current="step"]').text()).toContain('Resultado')
    // "Revisar respuestas" regresa a la revisión.
    await boton(wrapper, 'Revisar respuestas').trigger('click')
    expect(wrapper.find('.revision').exists()).toBe(true)
    await boton(wrapper, 'Ver resultado').trigger('click')
    expect(wrapper.text()).toContain('Método 1, Valor de transacción')
    expect(wrapper.text()).toContain('$ 127,491.00')
  })

  it('"Pregunta anterior" abre la respuesta previa para corregirla', async () => {
    api.obtenerAnalisis.mockResolvedValue(
      analisis({
        respuestas: { hay_compraventa: true },
        preguntas: [pregunta('restriccion_existe', 'C1')],
      }),
    )
    api.responderAnalisis.mockResolvedValue(
      analisis({ respuestas: { hay_compraventa: false }, preguntas: [] }),
    )
    const wrapper = await montar()
    expect(wrapper.find('.pregunta__texto').text()).toBe('¿restriccion_existe?')

    await boton(wrapper, 'Pregunta anterior').trigger('click')

    expect(wrapper.find('.pregunta__texto').text()).toBe('¿hay_compraventa?')
    expect(boton(wrapper, 'Sí').attributes('aria-pressed')).toBe('true')

    await boton(wrapper, 'No').trigger('click')
    await flushPromises()
    expect(api.responderAnalisis).toHaveBeenCalledWith(7, { hay_compraventa: false })
  })

  it('al corregir con la misma respuesta no llama a la API', async () => {
    api.obtenerAnalisis.mockResolvedValue(
      analisis({
        respuestas: { hay_compraventa: true },
        preguntas: [pregunta('restriccion_existe', 'C1')],
      }),
    )
    const wrapper = await montar()

    await wrapper.find('.recorrido .paso--respondido').trigger('click')
    await boton(wrapper, 'Sí').trigger('click')

    expect(api.responderAnalisis).not.toHaveBeenCalled()
    expect(wrapper.find('.pregunta__texto').text()).toBe('¿restriccion_existe?')
  })

  it('en la cascada avisa que el valor de transacción no aplica', async () => {
    api.obtenerAnalisis.mockResolvedValue(
      analisis({
        respuestas: { hay_compraventa: false },
        preguntas: [pregunta('hay_identicas_aceptadas', 'CM')],
        metodos_descartados: [
          { metodo: 1, regla: 'C1-F0-01', motivo: 'No hubo compraventa.', fundamento: 'Art. 64' },
        ],
      }),
    )

    const wrapper = await montar()

    expect(wrapper.text()).toContain('El valor de transacción no aplica')
    expect(wrapper.text()).toContain('No hubo compraventa.')
    expect(wrapper.find('.pregunta__ruta').text()).toBe('Métodos 2 a 6 / Método 2')
    expect(wrapper.find('.recorrido .paso--descarta').text()).toContain('F0')
  })

  it('muestra el error de la API sin perder la pregunta', async () => {
    api.obtenerAnalisis.mockResolvedValue(
      analisis({ preguntas: [pregunta('hay_compraventa', 'C1')] }),
    )
    api.responderAnalisis.mockRejectedValue(new ErrorApi(422, 'Revisa los datos.'))
    const wrapper = await montar()

    await boton(wrapper, 'No').trigger('click')
    await flushPromises()

    expect(wrapper.find('[role="alert"]').text()).toBe('Revisa los datos.')
    expect(wrapper.find('.pregunta__texto').text()).toBe('¿hay_compraventa?')
  })

  it('"Guardar borrador" regresa a las valoraciones', async () => {
    api.obtenerAnalisis.mockResolvedValue(
      analisis({ preguntas: [pregunta('hay_compraventa', 'C1')] }),
    )
    const wrapper = await montar()

    await boton(wrapper, 'Guardar borrador').trigger('click')
    await flushPromises()

    expect(wrapper.vm.$router.currentRoute.value.name).toBe('historial')
  })

  it('en la Capa 2 muestra la ayuda del Incoterm', async () => {
    api.obtenerAnalisis.mockResolvedValue(
      analisis({ metodo_sugerido: 1, preguntas: [pregunta('seguro', 'C2', 'decimal')] }),
    )

    const wrapper = await montar()

    expect(wrapper.text()).toContain('Incoterm EXW')
    expect(wrapper.text()).toContain('Calcular valor en aduana')
  })

  it('informa si el análisis no existe', async () => {
    api.obtenerAnalisis.mockRejectedValue(new ErrorApi(404, 'El análisis no existe.'))

    const wrapper = await montar()

    expect(wrapper.find('[role="alert"]').text()).toBe('El análisis no existe.')
  })

  it('con resultado pide confirmación y guarda la valoración como concluida', async () => {
    api.obtenerAnalisis.mockResolvedValue(analisis({ metodo_sugerido: 1 }))
    api.concluirAnalisis.mockResolvedValue(analisis({ estado: 'completo', metodo_sugerido: 1 }))
    const wrapper = await montar()

    const boton = wrapper.findAll('button').find((b) => b.text() === 'Guardar valoración')
    await boton.trigger('click')
    const dialogo = document.body.querySelector('[role="alertdialog"]')
    expect(dialogo.textContent).toContain('SEVA-2026-0007 se guardará como concluida')

    dialogo.querySelector('.boton--primario').click()
    await flushPromises()

    expect(api.concluirAnalisis).toHaveBeenCalledWith(7)
    expect(wrapper.text()).toContain('Concluida')
    expect(wrapper.findAll('button').some((b) => b.text() === 'Guardar valoración')).toBe(false)
    wrapper.unmount()
  })

  it('una valoración concluida no ofrece guardarla de nuevo', async () => {
    api.obtenerAnalisis.mockResolvedValue(analisis({ estado: 'completo', metodo_sugerido: 1 }))

    const wrapper = await montar()

    expect(wrapper.find('.volver').text()).toContain('SEVA-2026-0007')
    expect(wrapper.find('.volver').text()).toContain('Concluida')
    expect(wrapper.findAll('button').some((b) => b.text() === 'Guardar valoración')).toBe(false)
  })

  it('al terminar la aplicabilidad muestra las respuestas registradas y permite cambiarlas', async () => {
    api.obtenerAnalisis.mockResolvedValue(
      analisis({
        metodo_sugerido: 1,
        respuestas: { hay_compraventa: true, restriccion_existe: false },
        preguntas: [pregunta('flete_internacional', 'C2', 'decimal')],
      }),
    )
    const wrapper = await montar()

    const filas = wrapper.findAll('.revision .fila')
    expect(filas).toHaveLength(2)
    expect(filas[0].text()).toContain('F0')
    expect(filas[0].text()).toContain('¿hay_compraventa?')
    expect(filas[0].find('.fila__respuesta').text()).toBe('Sí')
    expect(wrapper.find('[aria-current="step"]').text()).toContain('Aplicabilidad')

    await filas[1].find('.fila__cambiar').trigger('click')
    expect(wrapper.find('.pregunta__texto').text()).toBe('¿restriccion_existe?')
    expect(boton(wrapper, 'No').attributes('aria-pressed')).toBe('true')

    // Con la misma respuesta se vuelve a la revisión; "Continuar con el cálculo" sigue.
    await boton(wrapper, 'No').trigger('click')
    expect(wrapper.find('.revision').exists()).toBe(true)
    await boton(wrapper, 'Continuar con el cálculo').trigger('click')
    expect(wrapper.find('.revision').exists()).toBe(false)
    expect(wrapper.text()).toContain('Cálculo del valor en aduana')
  })
})
