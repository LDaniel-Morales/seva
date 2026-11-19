// Menú lateral y ruta inicial según el rol (prototipo + CLAUDE.md §8).
// El agente trabaja sus valoraciones; el admin, además, consulta las de todos y los usuarios.

const MENU = {
  aduanero: [
    { nombre: 'inicio', texto: 'Inicio', icono: 'house' },
    { nombre: 'nuevo-analisis', texto: 'Nueva valoración', icono: 'plus-circle' },
    { nombre: 'historial', texto: 'Mis valoraciones', icono: 'folder-simple' },
  ],
  admin: [
    { nombre: 'inicio', texto: 'Inicio', icono: 'house' },
    { nombre: 'historial', texto: 'Historial general', icono: 'clock-counter-clockwise' },
    { nombre: 'usuarios', texto: 'Usuarios', icono: 'users' },
    // P2: el admin también puede crear valoraciones (CLAUDE.md §8).
    { nombre: 'nuevo-analisis', texto: 'Nueva valoración', icono: 'plus-circle' },
  ],
}

// Sección "Consulta": solo aparecen las entradas cuya ruta ya existe.
const CONSULTA = [
  { nombre: 'marco-legal', texto: 'Marco legal', icono: 'book-open' },
  { nombre: 'base-reglas', texto: 'Base de reglas', icono: 'tree-structure' },
]

export function menuPara(rol, existeRuta = () => true) {
  return {
    principal: MENU[rol] ?? MENU.aduanero,
    consulta: CONSULTA.filter((enlace) => existeRuta(enlace.nombre)),
  }
}

// A dónde llega cada rol al iniciar sesión.
export function inicioPara(rol) {
  return { name: rol === 'admin' ? 'historial' : 'inicio' }
}
