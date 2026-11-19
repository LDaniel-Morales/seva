import { beforeEach, describe, expect, it } from 'vitest'
import { createPinia, setActivePinia } from 'pinia'

import { useSesionStore } from '@/stores/sesion'
import { guardaDeSesion } from '../index'

function ruta(fullPath, meta = {}) {
  return { fullPath, meta }
}

function conSesion(rol) {
  const sesion = useSesionStore()
  sesion.token = 'tkn'
  sesion.usuario = { nombre: 'Ana', rol }
}

describe('guardaDeSesion', () => {
  beforeEach(() => {
    localStorage.clear()
    setActivePinia(createPinia())
  })

  it('manda al login a quien no tiene sesión, recordando el destino', () => {
    expect(guardaDeSesion(ruta('/historial'))).toEqual({
      name: 'login',
      query: { redirect: '/historial' },
    })
  })

  it('deja pasar a una ruta pública sin sesión', () => {
    expect(guardaDeSesion(ruta('/login', { publica: true, soloInvitado: true }))).toBe(true)
  })

  it('saca del login a quien ya tiene sesión', () => {
    conSesion('aduanero')

    expect(guardaDeSesion(ruta('/login', { publica: true, soloInvitado: true }))).toEqual({
      name: 'inicio',
    })
  })

  it('saca del login al admin hacia el historial general', () => {
    conSesion('admin')

    expect(guardaDeSesion(ruta('/login', { publica: true, soloInvitado: true }))).toEqual({
      name: 'historial',
    })
  })

  it('deja pasar a una ruta privada con sesión', () => {
    conSesion('aduanero')

    expect(guardaDeSesion(ruta('/'))).toBe(true)
  })

  it('limita las rutas por rol', () => {
    conSesion('aduanero')
    const usuarios = ruta('/usuarios', { roles: ['admin'] })

    expect(guardaDeSesion(usuarios)).toEqual({ name: 'inicio' })

    conSesion('admin')
    expect(guardaDeSesion(usuarios)).toBe(true)
  })
})
