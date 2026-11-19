import { defineStore } from 'pinia'
import { ref } from 'vue'

// Última miga de pan cuando depende de datos de la vista (folio, paso del asistente).
// El layout la limpia en cada cambio de ruta; la vista la vuelve a fijar al cargar.
export const useMigasStore = defineStore('migas', () => {
  const actual = ref(null) // { texto, mono? }

  function fijar(texto, { mono = false } = {}) {
    actual.value = texto ? { texto, mono } : null
  }

  function limpiar() {
    actual.value = null
  }

  return { actual, fijar, limpiar }
})
