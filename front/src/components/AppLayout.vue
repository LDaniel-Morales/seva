<script setup>
import { computed, ref, watch } from 'vue'
import { RouterLink, useRoute, useRouter } from 'vue-router'

import logoClaro from '@/assets/marca/seva-logo-claro.png'
import { useMigasStore } from '@/stores/migas'
import { useSesionStore } from '@/stores/sesion'
import { ROLES } from '@/utils/etiquetas'
import BaseDialog from './BaseDialog.vue'
import SevaIcon from './SevaIcon.vue'

const sesion = useSesionStore()
const migas = useMigasStore()
const route = useRoute()
const router = useRouter()

const confirmandoSalida = ref(false)

function salir() {
  confirmandoSalida.value = false
  sesion.cerrarSesion()
  router.push({ name: 'login' })
}

// Menú principal y sección "Consulta". "soloAdmin" oculta la entrada a los agentes.
const PRINCIPAL = [
  { nombre: 'inicio', texto: 'Inicio', icono: 'house' },
  { nombre: 'nuevo-analisis', texto: 'Nueva valoración', icono: 'plus-circle' },
  { nombre: 'historial', texto: 'Historial', icono: 'clock-counter-clockwise' },
  { nombre: 'usuarios', texto: 'Usuarios', icono: 'users', soloAdmin: true },
]
const CONSULTA = []

const visible = (enlace) => !enlace.soloAdmin || sesion.esAdmin
const principal = computed(() => PRINCIPAL.filter(visible))
const consulta = computed(() => CONSULTA.filter(visible))

// Migas: la sección (meta.padre) y la página; la vista puede fijar el último tramo.
watch(
  () => route.fullPath,
  () => migas.limpiar(),
)

const rutaMigas = computed(() => {
  const lista = []
  const padre = route.meta.padre && router.getRoutes().find((r) => r.name === route.meta.padre)
  if (padre) lista.push({ texto: padre.meta.titulo, a: { name: padre.name } })
  if (route.meta.titulo) {
    lista.push({ texto: route.meta.titulo, a: migas.actual ? { name: route.name } : null })
  }
  if (migas.actual) lista.push({ texto: migas.actual.texto, mono: migas.actual.mono })
  return lista.map((miga, i) => ({ ...miga, ultima: i === lista.length - 1 }))
})

const contenidoAmplio = computed(() => route.meta.ancho === 'amplio')
</script>

<template>
  <div class="app">
    <header class="encabezado">
      <div class="encabezado__marca">
        <img :src="logoClaro" alt="" class="encabezado__logo" />
        <span class="encabezado__nombre">SEVA</span>
        <span class="encabezado__divisor" aria-hidden="true" />
        <span class="encabezado__sistema">Sistema Experto de Valoración Aduanera</span>
      </div>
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
          <p class="lateral__nota">Prototipo académico, Ley Aduanera vigente 2026</p>
        </div>
      </nav>

      <main class="principal">
        <div
          class="principal__contenido"
          :class="{ 'principal__contenido--amplio': contenidoAmplio }"
        >
          <nav v-if="rutaMigas.length" class="migas" aria-label="Ruta">
            <template v-for="(miga, i) in rutaMigas" :key="i">
              <span v-if="i > 0" class="migas__separador" aria-hidden="true">/</span>
              <RouterLink v-if="miga.a && !miga.ultima" :to="miga.a" class="migas__enlace">
                {{ miga.texto }}
              </RouterLink>
              <span v-else class="migas__actual" :class="{ mono: miga.mono }" aria-current="page">
                {{ miga.texto }}
              </span>
            </template>
          </nav>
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

.encabezado {
  display: flex;
  flex-shrink: 0;
  align-items: center;
  gap: var(--space-6);
  height: var(--header-height);
  padding: 0 28px;
  background: var(--seva-forest-900);
}

.encabezado__marca {
  display: flex;
  align-items: center;
  gap: var(--space-3);
  min-width: 0;
}

.encabezado__logo {
  display: block;
  flex-shrink: 0;
  width: auto;
  height: 28px;
}

.encabezado__nombre {
  color: var(--seva-mint-400);
  font: var(--weight-bold) 20px/1 var(--font-display);
  letter-spacing: var(--tracking-tight);
}

.encabezado__divisor {
  flex-shrink: 0;
  width: 1px;
  height: 20px;
  margin: 0 4px;
  background: rgb(167 243 208 / 0.25);
}

.encabezado__sistema {
  overflow: hidden;
  color: #f0fdf7;
  font: var(--weight-medium) 14px/1 var(--font-body);
  text-overflow: ellipsis;
  white-space: nowrap;
}

.cuenta {
  display: grid;
  justify-items: end;
  gap: 2px;
  margin-left: auto;
  text-align: right;
}

.cuenta__nombre {
  color: #f0fdf7;
  font: var(--weight-semibold) 14px/1.3 var(--font-body);
}

.cuenta__rol {
  color: var(--fg-on-brand-2);
  font: var(--weight-regular) 12px/1.3 var(--font-body);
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
  color: var(--seva-emerald-700);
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
  padding: 24px 12px 8px;
  color: var(--fg-3);
  font: var(--weight-semibold) 11px var(--font-body);
  letter-spacing: 0.14em;
  text-transform: uppercase;
}

.lateral__pie {
  display: grid;
  gap: 10px;
  margin-top: auto;
  padding-top: var(--space-3);
  border-top: 1px solid var(--border-1);
}

.lateral__nota {
  padding: 0 12px;
  color: var(--fg-2);
  font-size: 12px;
  line-height: 1.5;
}

.principal {
  flex: 1;
  min-width: 0;
  overflow-y: auto;
  background: var(--bg-page);
}

.principal__contenido {
  max-width: calc(var(--content-width) + 112px);
  margin: 0 auto;
  padding: 28px 56px 80px;
}

.principal__contenido--amplio {
  max-width: calc(var(--content-width-wide) + 112px);
}

.migas {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: var(--space-2);
  min-height: 20px;
  margin-bottom: var(--space-6);
  color: var(--fg-3);
  font: var(--weight-regular) 13px var(--font-body);
}

.migas__separador {
  color: var(--seva-slate-300);
}

.migas__enlace {
  color: var(--fg-2);
  text-decoration: none;
}

.migas__enlace:hover {
  color: var(--seva-emerald-700);
}

.migas__actual {
  color: var(--fg-1);
  font-weight: var(--weight-medium);
}

@media (max-width: 1100px) {
  .encabezado__sistema,
  .encabezado__divisor {
    display: none;
  }

  .principal__contenido {
    padding: 24px 32px 64px;
  }
}
</style>
