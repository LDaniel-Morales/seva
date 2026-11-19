import { nextTick, onBeforeUnmount, watch } from 'vue'

const ENFOCABLES =
  'a[href], button:not([disabled]), input:not([disabled]), select:not([disabled]), textarea:not([disabled]), [tabindex]:not([tabindex="-1"])'

// Mientras "abierto" sea verdadero: enfoca el primer control del contenedor, mantiene Tab
// dentro de él, cierra con Esc y, al cerrarse, devuelve el foco a donde estaba.
export function useFocoAtrapado(contenedor, abierto, alCerrar) {
  let anterior = null

  function enfocables() {
    return contenedor.value ? [...contenedor.value.querySelectorAll(ENFOCABLES)] : []
  }

  function alTeclear(evento) {
    if (evento.key === 'Escape') {
      evento.preventDefault()
      alCerrar()
      return
    }
    if (evento.key !== 'Tab') return
    const lista = enfocables()
    if (!lista.length) return
    const primero = lista[0]
    const ultimo = lista[lista.length - 1]
    if (evento.shiftKey && document.activeElement === primero) {
      evento.preventDefault()
      ultimo.focus()
    } else if (!evento.shiftKey && document.activeElement === ultimo) {
      evento.preventDefault()
      primero.focus()
    }
  }

  watch(
    abierto,
    async (valor) => {
      if (valor) {
        anterior = document.activeElement
        document.addEventListener('keydown', alTeclear)
        await nextTick()
        const [primero] = enfocables()
        ;(primero ?? contenedor.value)?.focus()
      } else {
        document.removeEventListener('keydown', alTeclear)
        anterior?.focus?.()
        anterior = null
      }
    },
    { immediate: true },
  )

  onBeforeUnmount(() => document.removeEventListener('keydown', alTeclear))
}
