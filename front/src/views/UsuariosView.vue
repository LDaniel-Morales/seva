<script setup>
import { computed, reactive, ref } from 'vue'

import { actualizarUsuario, crearUsuario, listarUsuarios } from '@/api/usuarios'
import BaseAlert from '@/components/BaseAlert.vue'
import BaseButton from '@/components/BaseButton.vue'
import BaseDialog from '@/components/BaseDialog.vue'
import BaseDrawer from '@/components/BaseDrawer.vue'
import BaseInput from '@/components/BaseInput.vue'
import BasePill from '@/components/BasePill.vue'
import { useAvisosStore } from '@/stores/avisos'
import { useSesionStore } from '@/stores/sesion'
import { ROLES } from '@/utils/etiquetas'

// Gestión de usuarios (solo admin), como el prototipo: tabla, alta en panel lateral,
// desactivar con confirmación y reactivar directo. El rol se cambia desde la tabla (§8.3).
const OPCIONES_ROL = [
  { valor: 'aduanero', texto: ROLES.aduanero },
  { valor: 'admin', texto: ROLES.admin },
]
const VACIO = { nombre: '', correo: '', contrasena: '', rol: 'aduanero' }

const sesion = useSesionStore()
const avisos = useAvisosStore()
const usuarios = ref([])
const error = ref('')

const nuevo = reactive({ ...VACIO })
const creando = ref(false)
const panelAbierto = ref(false)
const errores = ref({})
const errorAlta = ref('')

const porDesactivar = ref(null)
const desactivando = ref(false)

const subtitulo = computed(() => {
  const total = usuarios.value.length
  const activos = usuarios.value.filter((u) => u.activo).length
  return `${total} ${total === 1 ? 'usuario' : 'usuarios'}, ${activos} ${activos === 1 ? 'activo' : 'activos'}`
})

async function cargar() {
  try {
    usuarios.value = await listarUsuarios()
  } catch (e) {
    error.value = e.message
  }
}

const esYo = (usuario) => usuario.id === sesion.usuario?.id

function abrirPanel() {
  Object.assign(nuevo, VACIO)
  errores.value = {}
  errorAlta.value = ''
  panelAbierto.value = true
}

function validar() {
  const e = {}
  if (!nuevo.nombre.trim()) e.nombre = 'Escriba el nombre completo.'
  if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(nuevo.correo.trim())) {
    e.correo = 'Escriba un correo válido.'
  }
  if (nuevo.contrasena.length < 8) e.contrasena = 'Use al menos 8 caracteres.'
  errores.value = e
  return Object.keys(e).length === 0
}

async function crear() {
  errorAlta.value = ''
  if (!validar()) return
  creando.value = true
  try {
    const usuario = await crearUsuario({
      ...nuevo,
      nombre: nuevo.nombre.trim(),
      correo: nuevo.correo.trim(),
    })
    panelAbierto.value = false
    avisos.mostrar(`Usuario ${usuario.nombre} creado`)
    await cargar()
  } catch (e) {
    errorAlta.value = e.message
  } finally {
    creando.value = false
  }
}

async function cambiar(usuario, cambios, aviso) {
  error.value = ''
  try {
    const actualizado = await actualizarUsuario(usuario.id, cambios)
    // La respuesta no trae el conteo de valoraciones: se conserva el de la lista.
    usuarios.value = usuarios.value.map((u) =>
      u.id === actualizado.id
        ? { ...u, ...actualizado, valoraciones: actualizado.valoraciones ?? u.valoraciones }
        : u,
    )
    avisos.mostrar(aviso)
  } catch (e) {
    error.value = e.message
  }
}

function alternar(usuario) {
  if (usuario.activo) porDesactivar.value = usuario
  else cambiar(usuario, { activo: true }, `${usuario.nombre} se activó`)
}

async function desactivar() {
  desactivando.value = true
  const usuario = porDesactivar.value
  await cambiar(usuario, { activo: false }, `${usuario.nombre} se desactivó`)
  desactivando.value = false
  porDesactivar.value = null
}

cargar()
</script>

<template>
  <section>
    <div class="pagina__encabezado">
      <div class="pagina__titulo">
        <h1>Usuarios</h1>
        <p class="pagina__contexto">{{ subtitulo }}</p>
      </div>
      <BaseButton @click="abrirPanel">Nuevo usuario</BaseButton>
    </div>

    <BaseAlert v-if="error" tono="error" :titulo="error" class="error" />

    <div class="tabla">
      <table aria-label="Usuarios">
        <thead>
          <tr>
            <th scope="col">Nombre</th>
            <th scope="col">Rol</th>
            <th scope="col">Estado</th>
            <th scope="col" class="numero">Valoraciones</th>
            <th scope="col"><span class="solo-lectores">Acciones</span></th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="usuario in usuarios" :key="usuario.id">
            <td>
              <span class="nombre">{{ usuario.nombre }}</span>
              <span class="correo">{{ usuario.correo }}</span>
            </td>
            <td>
              <span v-if="esYo(usuario)">{{ ROLES[usuario.rol] }}</span>
              <select
                v-else
                class="rol"
                :value="usuario.rol"
                :aria-label="`Rol de ${usuario.nombre}`"
                @change="
                  cambiar(
                    usuario,
                    { rol: $event.target.value },
                    `${usuario.nombre} ahora es ${ROLES[$event.target.value]}`,
                  )
                "
              >
                <option v-for="opcion in OPCIONES_ROL" :key="opcion.valor" :value="opcion.valor">
                  {{ opcion.texto }}
                </option>
              </select>
            </td>
            <td>
              <BasePill :variante="usuario.activo ? 'exito' : 'error'">
                {{ usuario.activo ? 'Activo' : 'Inactivo' }}
              </BasePill>
            </td>
            <td class="mono numero" :class="{ suave: usuario.rol === 'admin' }">
              {{ usuario.rol === 'admin' ? 'No aplica' : (usuario.valoraciones ?? 0) }}
            </td>
            <td class="accion">
              <span v-if="esYo(usuario)" class="suave">Sesión actual</span>
              <button
                v-else
                type="button"
                class="alternar"
                :class="{ 'alternar--peligro': usuario.activo }"
                @click="alternar(usuario)"
              >
                {{ usuario.activo ? 'Desactivar' : 'Activar' }}
              </button>
            </td>
          </tr>
        </tbody>
      </table>
    </div>

    <BaseDrawer :abierto="panelAbierto" titulo="Nuevo usuario" @cerrar="panelAbierto = false">
      <form id="nuevo-usuario" class="alta" novalidate @submit.prevent="crear">
        <BaseAlert v-if="errorAlta" tono="error" :titulo="errorAlta" />
        <BaseInput v-model="nuevo.nombre" etiqueta="Nombre completo" :error="errores.nombre" />
        <BaseInput
          v-model="nuevo.correo"
          etiqueta="Correo electrónico"
          type="email"
          autocomplete="off"
          :error="errores.correo"
        />
        <fieldset class="roles">
          <legend>Rol</legend>
          <div class="roles__opciones">
            <button
              v-for="opcion in OPCIONES_ROL"
              :key="opcion.valor"
              type="button"
              class="roles__opcion"
              :class="{ 'roles__opcion--elegida': nuevo.rol === opcion.valor }"
              :aria-pressed="nuevo.rol === opcion.valor"
              @click="nuevo.rol = opcion.valor"
            >
              {{ opcion.texto }}
            </button>
          </div>
        </fieldset>
        <BaseInput
          v-model="nuevo.contrasena"
          etiqueta="Contraseña temporal"
          type="password"
          autocomplete="new-password"
          ayuda="Mínimo 8 caracteres. Compártala con la persona por un medio seguro."
          :error="errores.contrasena"
        />
      </form>
      <template #pie>
        <BaseButton variante="fantasma" @click="panelAbierto = false">Cancelar</BaseButton>
        <BaseButton type="submit" form="nuevo-usuario" :disabled="creando">
          {{ creando ? 'Creando…' : 'Crear usuario' }}
        </BaseButton>
      </template>
    </BaseDrawer>

    <BaseDialog
      :abierto="!!porDesactivar"
      :titulo="`¿Desactivar a ${porDesactivar?.nombre}?`"
      texto="Ya no podrá iniciar sesión. Sus valoraciones se conservan."
      accion="Desactivar"
      peligro
      :ocupado="desactivando"
      @confirmar="desactivar"
      @cancelar="porDesactivar = null"
    />
  </section>
</template>

<style scoped>
.error {
  margin-bottom: 20px;
}

.tabla {
  overflow-x: auto;
  border: 1px solid var(--border-1);
  border-radius: var(--radius-lg);
  background: var(--bg-surface);
}

table {
  width: 100%;
  border-collapse: collapse;
  font-size: 14px;
}

th {
  padding: 12px 16px;
  background: var(--seva-forest-900);
  color: #fff;
  font: var(--weight-semibold) 13px var(--font-body);
  text-align: left;
  white-space: nowrap;
}

td {
  padding: 14px 16px;
  border-top: 1px solid var(--border-1);
  vertical-align: middle;
}

th:first-child,
td:first-child {
  padding-left: 20px;
}

th:last-child,
td:last-child {
  padding-right: 20px;
}

.nombre {
  display: block;
  font-weight: var(--weight-semibold);
}

.correo {
  display: block;
  color: var(--fg-2);
  font-size: 13px;
}

.rol {
  height: 34px;
  padding: 0 8px;
  border: 1px solid transparent;
  border-radius: var(--radius-sm);
  background: transparent;
  color: var(--fg-1);
  font: inherit;
  cursor: pointer;
}

.rol:hover,
.rol:focus {
  border-color: var(--border-2);
  background: var(--bg-surface);
}

.numero {
  text-align: right;
}

.mono {
  font-size: 13px;
}

.suave {
  color: var(--fg-2);
  font-size: 13px;
}

.accion {
  text-align: right;
  white-space: nowrap;
}

.alternar {
  height: 34px;
  padding: 0 12px;
  border: 1px solid var(--seva-emerald-600);
  border-radius: var(--radius-sm);
  background: var(--bg-surface);
  color: var(--seva-emerald-700);
  font: var(--weight-semibold) 13px var(--font-body);
  cursor: pointer;
}

.alternar--peligro {
  border-color: var(--seva-error-border);
  color: var(--seva-error-fg);
}

.alternar:hover {
  background: var(--bg-page);
}

.alta {
  display: grid;
  gap: 20px;
}

.roles {
  display: grid;
  gap: 8px;
  margin: 0;
  padding: 0;
  border: 0;
}

.roles legend {
  margin-bottom: 8px;
  padding: 0;
  font: var(--weight-medium) 14px var(--font-body);
}

.roles__opciones {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 8px;
}

.roles__opcion {
  height: 42px;
  border: 1px solid var(--border-2);
  border-radius: var(--radius-sm);
  background: var(--bg-surface);
  color: var(--fg-1);
  font: var(--weight-semibold) 14px var(--font-body);
  cursor: pointer;
}

.roles__opcion--elegida {
  border: 2px solid var(--seva-emerald-600);
  background: var(--bg-tint);
  color: var(--seva-forest-900);
}
</style>
