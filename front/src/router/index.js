import { createRouter, createWebHistory } from 'vue-router'

import { useSesionStore } from '@/stores/sesion'
import AnalisisView from '@/views/AnalisisView.vue'
import HistorialView from '@/views/HistorialView.vue'
import InicioView from '@/views/InicioView.vue'
import LoginView from '@/views/LoginView.vue'
import NuevoAnalisisView from '@/views/NuevoAnalisisView.vue'
import UsuariosView from '@/views/UsuariosView.vue'

// meta.publica: no requiere sesión · meta.soloInvitado: redirige a inicio si ya hay sesión
// meta.sinLayout: sin barra lateral · meta.roles: roles que pueden entrar
// meta.titulo y meta.padre: migas de pan · meta.ancho 'amplio': contenido a 1160 px
export const routes = [
  { path: '/', name: 'inicio', component: InicioView, meta: { titulo: 'Inicio' } },
  {
    path: '/analisis/nuevo',
    name: 'nuevo-analisis',
    component: NuevoAnalisisView,
    meta: { titulo: 'Nueva valoración' },
  },
  {
    path: '/analisis/:id(\\d+)',
    name: 'analisis',
    component: AnalisisView,
    meta: { padre: 'historial', ancho: 'amplio' },
  },
  {
    path: '/historial',
    name: 'historial',
    component: HistorialView,
    meta: { titulo: 'Historial', ancho: 'amplio' },
  },
  {
    path: '/usuarios',
    name: 'usuarios',
    component: UsuariosView,
    meta: { roles: ['admin'], titulo: 'Usuarios', ancho: 'amplio' },
  },
  {
    path: '/login',
    name: 'login',
    component: LoginView,
    meta: { publica: true, soloInvitado: true, sinLayout: true },
  },
  { path: '/:pathMatch(.*)*', redirect: { name: 'inicio' } },
]

export function guardaDeSesion(destino) {
  const sesion = useSesionStore()
  if (destino.meta.publica) {
    return destino.meta.soloInvitado && sesion.autenticado ? { name: 'inicio' } : true
  }
  if (!sesion.autenticado) {
    return { name: 'login', query: { redirect: destino.fullPath } }
  }
  if (destino.meta.roles && !destino.meta.roles.includes(sesion.usuario?.rol)) {
    return { name: 'inicio' }
  }
  return true
}

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes,
})

router.beforeEach(guardaDeSesion)

export default router
