<script setup>
import { computed, ref } from 'vue'
import { RouterLink, useRouter } from 'vue-router'

import logoClaro from '@/assets/marca/seva-logo-claro.png'
import { useSesionStore } from '@/stores/sesion'
import { ROLES } from '@/utils/etiquetas'
import { menuPara } from '@/utils/navegacion'
import BaseDialog from './BaseDialog.vue'
import SevaIcon from './SevaIcon.vue'

const sesion = useSesionStore()
const router = useRouter()

const confirmandoSalida = ref(false)

function salir() {
  confirmandoSalida.value = false
  sesion.cerrarSesion()
  router.push({ name: 'login' })
}

const menu = computed(() => menuPara(sesion.usuario?.rol, (nombre) => router.hasRoute(nombre)))
const principal = computed(() => menu.value.principal)
const consulta = computed(() => menu.value.consulta)
</script>

<template>
  <div class="app">
    <a href="#contenido" class="saltar">Saltar al contenido</a>
    <header class="encabezado">
      <img :src="logoClaro" alt="" class="encabezado__logo" />
      <span class="encabezado__nombre">SEVA</span>
      <span class="encabezado__divisor" aria-hidden="true" />
      <span class="encabezado__sistema">Sistema Experto de Valoración Aduanera</span>
      <div v-if="sesion.usuario" class="cuenta">
        <span class="cuenta__nombre">{{ sesion.usuario.nombre }}</span>
        <span class="cuenta__rol">{{ ROLES[sesion.usuario.rol] }}</span>
      </div>
    </header>

    <div class="cuerpo">
      <nav class="lateral" aria-label="Navegación principal">
        <RouterLink
          v-for="enlace in principal"
          :key="enlace.nombre"
          :to="{ name: enlace.nombre }"
          class="lateral__enlace"
        >
          <SevaIcon :nombre="enlace.icono" />
          <span>{{ enlace.texto }}</span>
        </RouterLink>

        <template v-if="consulta.length">
          <p class="lateral__seccion">Consulta</p>
          <RouterLink
            v-for="enlace in consulta"
            :key="enlace.nombre"
            :to="{ name: enlace.nombre }"
            class="lateral__enlace"
          >
            <SevaIcon :nombre="enlace.icono" />
            <span>{{ enlace.texto }}</span>
          </RouterLink>
        </template>

        <div class="lateral__pie">
          <button
            type="button"
            class="lateral__enlace lateral__salir"
            @click="confirmandoSalida = true"
          >
            <SevaIcon nombre="sign-out" />
            <span>Cerrar sesión</span>
          </button>
        </div>
      </nav>

      <main id="contenido" class="principal" tabindex="-1">
        <div class="principal__contenido">
          <slot />
        </div>
      </main>
    </div>

    <BaseDialog
      :abierto="confirmandoSalida"
      titulo="¿Desea cerrar sesión?"
      accion="Cerrar sesión"
      @confirmar="salir"
      @cancelar="confirmandoSalida = false"
    />
  </div>
</template>

<style scoped>
.app {
  display: flex;
  flex-direction: column;
  height: 100vh;
  overflow: hidden;
}

.saltar {
  position: absolute;
  top: -48px;
  left: 16px;
  z-index: 80;
  padding: 10px 16px;
  border-radius: var(--radius-sm);
  background: var(--bg-surface);
  color: var(--seva-forest-900);
  font: var(--weight-semibold) 14px var(--font-body);
}

.saltar:focus {
  top: 12px;
}

.principal:focus {
  box-shadow: none;
}

.encabezado {
  display: flex;
  flex-shrink: 0;
  align-items: center;
  gap: 14px;
  height: var(--header-height);
  padding: 0 28px;
  background: var(--seva-forest-900);
}

.encabezado__logo {
  display: block;
  flex-shrink: 0;
  width: auto;
  height: 30px;
}

.encabezado__nombre {
  color: var(--seva-mint-400);
  font: var(--weight-bold) 21px/1 var(--font-display);
  letter-spacing: var(--tracking-tight);
}

.encabezado__divisor {
  flex-shrink: 0;
  width: 1px;
  height: 22px;
  margin: 0 4px;
  background: rgb(167 243 208 / 0.25);
}

.encabezado__sistema {
  overflow: hidden;
  color: var(--fg-on-brand-2);
  font: var(--weight-medium) 14px var(--font-body);
  text-overflow: ellipsis;
  white-space: nowrap;
}

.cuenta {
  display: grid;
  justify-items: end;
  margin-left: auto;
  text-align: right;
}

.cuenta__nombre {
  color: #fff;
  font: var(--weight-semibold) 14px/1.35 var(--font-body);
}

.cuenta__rol {
  color: var(--fg-on-brand-2);
  font: var(--weight-regular) 12px/1.35 var(--font-body);
}

.cuerpo {
  display: flex;
  flex: 1;
  min-height: 0;
}

.lateral {
  display: flex;
  flex-direction: column;
  flex-shrink: 0;
  gap: 2px;
  width: var(--sidebar-width);
  padding: 24px 14px 20px;
  overflow-y: auto;
  border-right: 1px solid var(--border-1);
  background: var(--bg-surface);
}

.lateral__enlace {
  display: flex;
  align-items: center;
  gap: var(--space-3);
  height: 40px;
  padding: 0 12px;
  border: 0;
  border-radius: var(--radius-sm);
  background: transparent;
  color: var(--fg-1);
  font: var(--weight-medium) 14px var(--font-body);
  text-align: left;
  text-decoration: none;
  cursor: pointer;
  transition: background var(--dur-fast);
}

.lateral__enlace :deep(.icono) {
  color: var(--fg-3);
}

.lateral__enlace:hover {
  background: var(--seva-slate-100);
  color: var(--fg-1);
}

.lateral__enlace.router-link-active {
  background: var(--seva-mint-50);
  color: var(--seva-forest-900);
  font-weight: var(--weight-semibold);
}

.lateral__enlace.router-link-active :deep(.icono) {
  color: var(--seva-emerald-700);
}

/* "Inicio" (/) solo se marca cuando es la ruta exacta. */
.lateral__enlace[href='/'].router-link-active:not(.router-link-exact-active) {
  background: transparent;
  color: var(--fg-1);
  font-weight: var(--weight-medium);
}

.lateral__enlace[href='/'].router-link-active:not(.router-link-exact-active) :deep(.icono) {
  color: var(--fg-3);
}

.lateral__seccion {
  padding: 22px 12px 6px;
  color: var(--fg-3);
  font: var(--weight-medium) 12px var(--font-body);
}

.lateral__pie {
  margin-top: auto;
  padding-top: var(--space-4);
  border-top: 1px solid var(--border-1);
}

.lateral__salir {
  width: 100%;
}

.principal {
  flex: 1;
  min-width: 0;
  overflow-y: auto;
  background: var(--bg-page);
}

.principal__contenido {
  max-width: var(--content-width);
  margin: 0 auto;
  padding: 44px 56px 80px;
}

@media (max-width: 1100px) {
  .encabezado__sistema,
  .encabezado__divisor {
    display: none;
  }

  .principal__contenido {
    padding: 32px 32px 64px;
  }
}
</style>
