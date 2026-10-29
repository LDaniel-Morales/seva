import { solicitar } from './cliente'

export function iniciarSesion(correo, contrasena) {
  return solicitar('/auth/login', { metodo: 'POST', cuerpo: { correo, contrasena } })
}

export function obtenerYo() {
  return solicitar('/auth/yo')
}
