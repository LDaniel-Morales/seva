import { beforeEach, describe, expect, it, vi } from 'vitest'
import { createPinia, setActivePinia } from 'pinia'

import * as auth from '@/api/auth'
import { ErrorApi } from '@/api/cliente'
import { useSesionStore } from '../sesion'

vi.mock('@/api/auth')

const USUARIO = { id: 1, nombre: 'Ana', correo: 'ana@seva.mx', rol: 'aduanero' }

describe('store de sesión', () => {
  beforeEach(() => {
    localStorage.clear()
    vi.resetAllMocks()
    setActivePinia(createPinia())
  })

  it('inicia sesión y la guarda en el navegador', async () => {
    auth.iniciarSesion.mockResolvedValue({ access_token: 'tkn', usuario: USUARIO })
    const sesion = useSesionStore()

    await sesion.iniciarSesion('ana@seva.mx', 'secreta')

    expect(sesion.autenticado).toBe(true)
    expect(sesion.esAdmin).toBe(false)
    expect(JSON.parse(localStorage.getItem('seva.sesion')).token).toBe('tkn')
  })

  it('recupera la sesión guardada', () => {
    localStorage.setItem('seva.sesion', JSON.stringify({ token: 'tkn', usuario: USUARIO }))

    expect(useSesionStore().usuario.nombre).toBe('Ana')
  })

  it('cierra la sesión y limpia el navegador', async () => {
    auth.iniciarSesion.mockResolvedValue({ access_token: 'tkn', usuario: USUARIO })
    const sesion = useSesionStore()
    await sesion.iniciarSesion('ana@seva.mx', 'secreta')

    sesion.cerrarSesion()

    expect(sesion.autenticado).toBe(false)
    expect(localStorage.getItem('seva.sesion')).toBeNull()
  })

  it('cierra la sesión si la API ya no la reconoce', async () => {
    localStorage.setItem('seva.sesion', JSON.stringify({ token: 'tkn', usuario: USUARIO }))
    auth.obtenerYo.mockRejectedValue(new ErrorApi(401, 'Expiró.'))
    const sesion = useSesionStore()

    await sesion.verificarSesion()

    expect(sesion.autenticado).toBe(false)
  })

  it('conserva la sesión si la API no responde', async () => {
    localStorage.setItem('seva.sesion', JSON.stringify({ token: 'tkn', usuario: USUARIO }))
    auth.obtenerYo.mockRejectedValue(new ErrorApi(0, 'Sin conexión.'))
    const sesion = useSesionStore()

    await sesion.verificarSesion()

    expect(sesion.autenticado).toBe(true)
  })

  it('refresca los datos del usuario al verificar', async () => {
    localStorage.setItem('seva.sesion', JSON.stringify({ token: 'tkn', usuario: USUARIO }))
    auth.obtenerYo.mockResolvedValue({ ...USUARIO, rol: 'admin' })
    const sesion = useSesionStore()

    await sesion.verificarSesion()

    expect(sesion.esAdmin).toBe(true)
  })
})
