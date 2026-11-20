import { beforeEach, describe, expect, it, vi } from 'vitest'
import { flushPromises, mount } from '@vue/test-utils'
import { createPinia, setActivePinia } from 'pinia'
import { createMemoryHistory, createRouter } from 'vue-router'

import * as api from '@/api/estadisticas'
import { ErrorApi } from '@/api/cliente'
import { routes } from '@/router'
import { useSesionStore } from '@/stores/sesion'
import InicioView from '../InicioView.vue'

vi.mock('@/api/estadisticas')

const RESUMEN = {
  total: 3,
  borradores: 1,
  completos: 2,
  por_metodo: [1, 2, 3, 4, 5, 6].map((metodo) => ({ metodo, total: metodo === 1 ? 2 : 0 })),
  ultimos: [
    {
      id: 9,
      estado: 'completo',
      metodo_sugerido: 1,
      usuario_nombre: 'Ana',
      creado_en: '2026-10-29T08:00:00Z',
    },
  ],
}

async function montar(rol = 'aduanero') {
  const sesion = useSesionStore()
  sesion.token = 'tkn'
  sesion.usuario = { nombre: 'Ana', rol }
  const router = createRouter({ history: createMemoryHistory(), routes })
  router.push('/')
  await router.isReady()
  const wrapper = mount(InicioView, { global: { plugins: [router] } })
  await flushPromises()
  return wrapper
}

describe('InicioView', () => {
  beforeEach(() => {
    localStorage.clear()
    vi.resetAllMocks()
    setActivePinia(createPinia())
  })

  it('muestra las cifras, la distribución y los últimos análisis', async () => {
    api.obtenerResumen.mockResolvedValue(RESUMEN)

    const wrapper = await montar()

    expect(wrapper.findAll('.cifra').map((c) => c.text())).toEqual(['3', '2', '1'])
    expect(wrapper.find('.distribucion').text()).toContain('Valor de transacción')
    expect(wrapper.text()).toContain('Análisis #9')
    expect(wrapper.text()).toContain('Método 1, Valor de transacción')
    // Sin subtítulos ni pie de página para el agente.
    expect(wrapper.find('.pagina__contexto').exists()).toBe(false)
    expect(wrapper.text()).not.toContain('Base de conocimiento')
  })

  it('el admin ve el resumen de todos', async () => {
    api.obtenerResumen.mockResolvedValue(RESUMEN)

    const wrapper = await montar('admin')

    expect(wrapper.text()).toContain('Valoraciones de todos los agentes.')
    expect(wrapper.text()).toContain('· Ana')
  })

  it('muestra el error de la API', async () => {
    api.obtenerResumen.mockRejectedValue(new ErrorApi(0, 'No se pudo conectar con el servidor.'))

    const wrapper = await montar()

    expect(wrapper.find('[role="alert"]').text()).toBe('No se pudo conectar con el servidor.')
  })
})
