// Cliente HTTP de la API de SEVA: agrega el token y traduce los errores a mensajes en español.

const URL_API = import.meta.env.VITE_API_URL ?? 'http://localhost:8000'

export class ErrorApi extends Error {
  constructor(estado, mensaje) {
    super(mensaje)
    this.name = 'ErrorApi'
    this.estado = estado
  }
}

// Se configuran desde main.js para no acoplar el cliente al store de sesión.
let obtenerToken = () => null
let alNoAutorizado = () => {}

export function configurarCliente({ token, noAutorizado }) {
  obtenerToken = token
  alNoAutorizado = noAutorizado
}

export async function solicitar(ruta, { metodo = 'GET', cuerpo } = {}) {
  const encabezados = { Accept: 'application/json' }
  if (cuerpo !== undefined) encabezados['Content-Type'] = 'application/json'
  const token = obtenerToken()
  if (token) encabezados.Authorization = `Bearer ${token}`

  let respuesta
  try {
    respuesta = await fetch(`${URL_API}${ruta}`, {
      method: metodo,
      headers: encabezados,
      body: cuerpo === undefined ? undefined : JSON.stringify(cuerpo),
    })
  } catch {
    throw new ErrorApi(0, 'No se pudo conectar con el servidor. Revisa tu conexión.')
  }

  const datos = respuesta.status === 204 ? null : await respuesta.json().catch(() => null)
  if (!respuesta.ok) {
    // Un 401 con token significa que la sesión expiró o se revocó.
    if (respuesta.status === 401 && token) alNoAutorizado()
    throw new ErrorApi(respuesta.status, mensajeDeError(respuesta.status, datos))
  }
  return datos
}

function mensajeDeError(estado, datos) {
  if (typeof datos?.detail === 'string') return datos.detail
  if (estado === 422) return 'Revisa los datos capturados.'
  return 'Ocurrió un error inesperado. Intenta de nuevo.'
}
