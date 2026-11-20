import { createRouter, createWebHistory } from 'vue-router'

import { useSesionStore } from '@/stores/sesion'
import { inicioPara } from '@/utils/navegacion'
import AnalisisView from '@/views/AnalisisView.vue'
import BaseReglasView from '@/views/BaseReglasView.vue'
import DetalleAnalisisView from '@/views/DetalleAnalisisView.vue'
import DictamenView from '@/views/DictamenView.vue'
import HistorialView from '@/views/HistorialView.vue'
import InicioView from '@/views/InicioView.vue'
import LoginView from '@/views/LoginView.vue'
import MarcoLegalView from '@/views/MarcoLegalView.vue'
import NuevoAnalisisView from '@/views/NuevoAnalisisView.vue'
import UsuariosView from '@/views/UsuariosView.vue'

// meta.publica: no requiere sesión · meta.soloInvitado: redirige a inicio si ya hay sesión
// meta.sinLayout: sin barra lateral · meta.roles: roles que pueden entrar
export const routes = [
  { path: '/', name: 'inicio', component: InicioView },
  { path: '/analisis/nuevo', name: 'nuevo-analisis', component: NuevoAnalisisView },
  { path: '/analisis/:id(\\d+)', name: 'analisis', component: DetalleAnalisisView },
  // Asistente de un borrador: continúa donde se quedó. Una concluida regresa al detalle.
  {
    path: '/analisis/:id(\\d+)/continuar',
    name: 'continuar-analisis',
    component: AnalisisView,
  },
  // Dictamen imprimible (sin menú): "Descargar PDF" lo abre con ?imprimir=1.
  {
    path: '/analisis/:id(\\d+)/dictamen',
    name: 'dictamen',
    component: DictamenView,
    meta: { sinLayout: true },
  },
  { path: '/historial', name: 'historial', component: HistorialView },
  { path: '/usuarios', name: 'usuarios', component: UsuariosView, meta: { roles: ['admin'] } },
  {
    path: '/marco-legal',
    name: 'marco-legal',
    component: MarcoLegalView,
    // /marco-legal?art=64 abre el visor en ese artículo.
    props: (ruta) => ({ articulo: Number(ruta.query.art) || null }),
  },
  { path: '/base-reglas', name: 'base-reglas', component: BaseReglasView },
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
    return destino.meta.soloInvitado && sesion.autenticado ? inicioPara(sesion.usuario?.rol) : true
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
