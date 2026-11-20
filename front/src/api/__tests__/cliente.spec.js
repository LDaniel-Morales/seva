import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'

import { ErrorApi, configurarCliente, solicitar } from '../cliente'

function respuesta(estado, cuerpo) {
  return { ok: estado < 400, status: estado, json: async () => cuerpo }
}

describe('solicitar', () => {
  let noAutorizado

  beforeEach(() => {
    noAutorizado = vi.fn()
    configurarCliente({ token: () => 'token-123', noAutorizado })
  })

  afterEach(() => {
    vi.unstubAllGlobals()
  })

  it('envía el token y el cuerpo como JSON', async () => {
    const fetch = vi.fn().mockResolvedValue(respuesta(200, { ok: true }))
    vi.stubGlobal('fetch', fetch)

    const datos = await solicitar('/auth/login', { metodo: 'POST', cuerpo: { correo: 'a@b.mx' } })

    const [url, opciones] = fetch.mock.calls[0]
    expect(url).toMatch(/\/auth\/login$/)
    expect(opciones.method).toBe('POST')
    expect(opciones.headers.Authorization).toBe('Bearer token-123')
    expect(opciones.headers['Content-Type']).toBe('application/json')
    expect(JSON.parse(opciones.body)).toEqual({ correo: 'a@b.mx' })
    expect(datos).toEqual({ ok: true })
  })

  it('usa el mensaje de la API en los errores', async () => {
    vi.stubGlobal('fetch', vi.fn().mockResolvedValue(respuesta(403, { detail: 'Sin permiso.' })))

    await expect(solicitar('/usuarios')).rejects.toEqual(new ErrorApi(403, 'Sin permiso.'))
  })

  it('traduce los errores de validación', async () => {
    vi.stubGlobal('fetch', vi.fn().mockResolvedValue(respuesta(422, { detail: [{}] })))

    await expect(solicitar('/auth/login')).rejects.toThrow('Revisa los datos capturados.')
  })

  it('informa cuando no hay conexión', async () => {
    vi.stubGlobal('fetch', vi.fn().mockRejectedValue(new TypeError('Failed to fetch')))

    const error = await solicitar('/health').catch((e) => e)

    expect(error.estado).toBe(0)
    expect(error.message).toMatch(/No se pudo conectar/)
  })

  it('avisa de la sesión vencida solo si se envió un token', async () => {
    vi.stubGlobal('fetch', vi.fn().mockResolvedValue(respuesta(401, { detail: 'Expiró.' })))

    await solicitar('/auth/yo').catch(() => {})
    configurarCliente({ token: () => null, noAutorizado })
    await solicitar('/auth/login').catch(() => {})

    expect(noAutorizado).toHaveBeenCalledTimes(1)
  })
})
