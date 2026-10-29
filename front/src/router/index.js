import { createRouter, createWebHistory } from 'vue-router'

import InicioView from '@/views/InicioView.vue'

export const routes = [{ path: '/', name: 'inicio', component: InicioView }]

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes,
})

export default router
