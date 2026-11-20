import { computed, ref } from 'vue'
import { defineStore } from 'pinia'

import * as auth from '@/api/auth'

const CLAVE = 'seva.sesion'

function leerGuardada() {
  try {
    return JSON.parse(localStorage.getItem(CLAVE)) ?? {}
  } catch {
    return {}
  }
}

export const useSesionStore = defineStore('sesion', () => {
  const guardada = leerGuardada()
  const token = ref(guardada.token ?? null)
  const usuario = ref(guardada.usuario ?? null)

  const autenticado = computed(() => Boolean(token.value))
  const esAdmin = computed(() => usuario.value?.rol === 'admin')

  function guardar() {
    try {
      localStorage.setItem(CLAVE, JSON.stringify({ token: token.value, usuario: usuario.value }))
    } catch {
      // Sin almacenamiento la sesión dura solo mientras la pestaña esté abierta.
    }
  }

  async function iniciarSesion(correo, contrasena) {
    const datos = await auth.iniciarSesion(correo, contrasena)
    token.value = datos.access_token
    usuario.value = datos.usuario
    guardar()
  }

  // Confirma con la API que la sesión guardada sigue vigente y refresca al usuario.
  async function verificarSesion() {
    if (!token.value) return
    try {
      usuario.value = await auth.obtenerYo()
      guardar()
    } catch (error) {
      if (error.estado === 401) cerrarSesion()
    }
  }

  function cerrarSesion() {
    token.value = null
    usuario.value = null
    try {
      localStorage.removeItem(CLAVE)
    } catch {
      // Nada que limpiar.
    }
  }

  return {
    token,
    usuario,
    autenticado,
    esAdmin,
    iniciarSesion,
    verificarSesion,
    cerrarSesion,
  }
})
