import { defineStore } from 'pinia'
import { ref } from 'vue'

export const DURACION_AVISO_MS = 2800

// Aviso temporal ("Valoración SEVA-2026-0012 guardada"). Solo hay uno a la vez.
export const useAvisosStore = defineStore('avisos', () => {
  const texto = ref('')
  let temporizador = null

  function mostrar(mensaje) {
    clearTimeout(temporizador)
    texto.value = mensaje
    temporizador = setTimeout(() => (texto.value = ''), DURACION_AVISO_MS)
  }

  function ocultar() {
    clearTimeout(temporizador)
    texto.value = ''
  }

  return { texto, mostrar, ocultar }
})
