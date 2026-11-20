import { ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'

import { listarAnalisis } from '@/api/analisis'

export const TAMANO_PAGINA = 20

// Lista de valoraciones cuyos filtros viven en la URL (se puede recargar o compartir tal cual).
// campos: filtros que se leen de la consulta y se envían a la API.
export function useListaValoraciones(campos) {
  const route = useRoute()
  const router = useRouter()
  const filtros = ref(Object.fromEntries(campos.map((campo) => [campo, ''])))
  const pagina = ref(null)
  const cargando = ref(true)
  const error = ref('')

  async function cargar(consulta) {
    filtros.value = Object.fromEntries(campos.map((campo) => [campo, consulta[campo] ?? '']))
    cargando.value = true
    error.value = ''
    try {
      pagina.value = await listarAnalisis({
        ...filtros.value,
        pagina: consulta.pagina ?? 1,
        tamano: TAMANO_PAGINA,
      })
    } catch (e) {
      error.value = e.message
    } finally {
      cargando.value = false
    }
  }

  function aplicar(numeroPagina = 1) {
    const consulta = Object.fromEntries(
      campos.filter((c) => String(filtros.value[c]).trim()).map((c) => [c, filtros.value[c]]),
    )
    if (numeroPagina > 1) consulta.pagina = String(numeroPagina)
    router.push({ name: route.name, query: consulta })
  }

  function limpiar() {
    filtros.value = Object.fromEntries(campos.map((campo) => [campo, '']))
    aplicar()
  }

  function abrir(fila) {
    router.push({ name: 'analisis', params: { id: fila.id } })
  }

  const hayFiltros = () => campos.some((campo) => route.query[campo])

  watch(() => route.query, cargar, { immediate: true })

  return { filtros, pagina, cargando, error, aplicar, limpiar, abrir, hayFiltros }
}
