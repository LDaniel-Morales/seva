<script setup>
import { reactive, ref } from 'vue'

import { actualizarUsuario, crearUsuario, listarUsuarios } from '@/api/usuarios'
import BaseButton from '@/components/BaseButton.vue'
import BaseCard from '@/components/BaseCard.vue'
import BaseInput from '@/components/BaseInput.vue'
import BaseSelect from '@/components/BaseSelect.vue'
import EyebrowLabel from '@/components/EyebrowLabel.vue'
import { useSesionStore } from '@/stores/sesion'
import { ROLES } from '@/utils/etiquetas'

const OPCIONES_ROL = Object.entries(ROLES).map(([valor, texto]) => ({ valor, texto }))
const VACIO = { nombre: '', correo: '', contrasena: '', rol: 'aduanero' }

const sesion = useSesionStore()
const usuarios = ref([])
const nuevo = reactive({ ...VACIO })
const errores = ref({})
const mensaje = ref('')
const error = ref('')
const enviando = ref(false)

async function cargar() {
  try {
    usuarios.value = await listarUsuarios()
  } catch (e) {
    error.value = e.message
  }
}

function validar() {
  const e = {}
  if (!nuevo.nombre.trim()) e.nombre = 'Escribe el nombre.'
  if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(nuevo.correo.trim()))
    e.correo = 'Escribe un correo válido.'
  if (nuevo.contrasena.length < 8) e.contrasena = 'Usa al menos 8 caracteres.'
  errores.value = e
  return Object.keys(e).length === 0
}

async function crear() {
  mensaje.value = ''
  error.value = ''
  if (!validar()) return
  enviando.value = true
  try {
    const usuario = await crearUsuario({ ...nuevo, nombre: nuevo.nombre.trim() })
    mensaje.value = `Se registró a ${usuario.nombre} (${usuario.correo}).`
    Object.assign(nuevo, VACIO)
    await cargar()
  } catch (e) {
    error.value = e.message
  } finally {
    enviando.value = false
  }
}

async function cambiar(usuario, cambios) {
  mensaje.value = ''
  error.value = ''
  try {
    const actualizado = await actualizarUsuario(usuario.id, cambios)
    usuarios.value = usuarios.value.map((u) => (u.id === actualizado.id ? actualizado : u))
  } catch (e) {
    error.value = e.message
  }
}

function esYo(usuario) {
  return usuario.correo === sesion.usuario?.correo
}

cargar()
</script>

<template>
  <section class="vista">
    <header>
      <EyebrowLabel>Administración</EyebrowLabel>
      <h1>Usuarios</h1>
    </header>

    <p v-if="mensaje" class="vista__mensaje" role="status">{{ mensaje }}</p>
    <p v-if="error" class="vista__error" role="alert">{{ error }}</p>

    <BaseCard eyebrow="Alta" titulo="Registrar un usuario">
      <form class="alta" novalidate @submit.prevent="crear">
        <BaseInput v-model="nuevo.nombre" etiqueta="Nombre" :error="errores.nombre" />
        <BaseInput
          v-model="nuevo.correo"
          etiqueta="Correo"
          type="email"
          autocomplete="off"
          :error="errores.correo"
        />
        <BaseInput
          v-model="nuevo.contrasena"
          etiqueta="Contraseña inicial"
          type="password"
          autocomplete="new-password"
          ayuda="Mínimo 8 caracteres. Compártela con la persona por un medio seguro."
          :error="errores.contrasena"
        />
        <BaseSelect v-model="nuevo.rol" etiqueta="Rol" :opciones="OPCIONES_ROL" />
        <div class="alta__acciones">
          <BaseButton type="submit" :disabled="enviando">
            {{ enviando ? 'Registrando…' : 'Registrar usuario' }}
          </BaseButton>
        </div>
      </form>
    </BaseCard>

    <BaseCard :eyebrow="`${usuarios.length} usuarios`" titulo="Usuarios registrados">
      <p class="vista__nota">
        Los usuarios no se borran: se desactivan para conservar su historial de análisis.
      </p>
      <div class="tabla">
        <table>
          <thead>
            <tr>
              <th scope="col">Nombre</th>
              <th scope="col">Correo</th>
              <th scope="col">Rol</th>
              <th scope="col">Estado</th>
              <th scope="col"><span class="oculto">Acciones</span></th>
            </tr>
          </thead>
          <tbody>
            <tr
              v-for="usuario in usuarios"
              :key="usuario.id"
              :class="{ inactivo: !usuario.activo }"
            >
              <td>
                {{ usuario.nombre }}
                <small v-if="esYo(usuario)">(tú)</small>
              </td>
              <td>{{ usuario.correo }}</td>
              <td>
                <select
                  :value="usuario.rol"
                  :disabled="esYo(usuario)"
                  :aria-label="`Rol de ${usuario.nombre}`"
                  @change="cambiar(usuario, { rol: $event.target.value })"
                >
                  <option v-for="opcion in OPCIONES_ROL" :key="opcion.valor" :value="opcion.valor">
                    {{ opcion.texto }}
                  </option>
                </select>
              </td>
              <td>
                <span
                  class="estado"
                  :class="usuario.activo ? 'estado--activo' : 'estado--inactivo'"
                >
                  {{ usuario.activo ? 'Activo' : 'Inactivo' }}
                </span>
              </td>
              <td>
                <BaseButton
                  variante="secundario"
                  :disabled="esYo(usuario)"
                  @click="cambiar(usuario, { activo: !usuario.activo })"
                >
                  {{ usuario.activo ? 'Desactivar' : 'Reactivar' }}
                </BaseButton>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </BaseCard>
  </section>
</template>

<style scoped>
.vista {
  display: flex;
  flex-direction: column;
  gap: var(--espacio-6);
  max-width: 1100px;
}

.alta {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
  align-items: start;
  gap: var(--espacio-4);
}

.alta__acciones {
  grid-column: 1 / -1;
  display: flex;
  justify-content: flex-end;
}

.tabla {
  overflow-x: auto;
}

table {
  width: 100%;
  border-collapse: collapse;
  font-size: 0.875rem;
}

th,
td {
  padding: var(--espacio-3) var(--espacio-2);
  border-bottom: 1px solid var(--color-borde);
  text-align: left;
  white-space: nowrap;
}

th {
  font-size: 0.75rem;
  letter-spacing: 0.08em;
  text-transform: uppercase;
  color: var(--color-texto-suave);
}

td small {
  color: var(--color-texto-suave);
}

select {
  padding: var(--espacio-1) var(--espacio-2);
  border: 1px solid var(--color-borde);
  border-radius: var(--radio-control);
  background: var(--color-superficie);
  font: inherit;
}

.inactivo td:not(:last-child) {
  color: var(--color-texto-suave);
}

.estado {
  padding: 2px var(--espacio-2);
  border-radius: 999px;
  font-size: 0.75rem;
  font-weight: 600;
}

.estado--activo {
  background: var(--color-menta-suave);
  color: var(--color-bosque);
}

.estado--inactivo {
  background: var(--color-fondo);
  color: var(--color-texto-suave);
}

.oculto {
  position: absolute;
  width: 1px;
  height: 1px;
  overflow: hidden;
  clip-path: inset(50%);
}

.vista__nota {
  margin-bottom: var(--espacio-3);
  font-size: 0.875rem;
  color: var(--color-texto-suave);
}

.vista__mensaje,
.vista__error {
  padding: var(--espacio-2) var(--espacio-3);
  border-radius: var(--radio-control);
  font-size: 0.875rem;
}

.vista__mensaje {
  background: var(--color-menta-suave);
  color: var(--color-bosque);
}

.vista__error {
  background: #fef2f2;
  color: var(--color-error);
}
</style>
