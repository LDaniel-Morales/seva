import { solicitar } from './cliente'

export function listarUsuarios() {
  return solicitar('/usuarios')
}

export function crearUsuario(datos) {
  return solicitar('/usuarios', { metodo: 'POST', cuerpo: datos })
}

// cambios: { nombre?, rol?, activo? }
export function actualizarUsuario(id, cambios) {
  return solicitar(`/usuarios/${id}`, { metodo: 'PATCH', cuerpo: cambios })
}
