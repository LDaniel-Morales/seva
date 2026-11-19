<script setup>
import { computed, reactive, ref, watch } from 'vue'
import { RouterLink, useRoute, useRouter } from 'vue-router'

import { listarAnalisis } from '@/api/analisis'
import { listarUsuarios } from '@/api/usuarios'
import BaseButton from '@/components/BaseButton.vue'
import BaseCard from '@/components/BaseCard.vue'
import BaseInput from '@/components/BaseInput.vue'
import BaseSelect from '@/components/BaseSelect.vue'
import { useSesionStore } from '@/stores/sesion'
import { ESTADOS, METODOS } from '@/utils/etiquetas'
import { formatearFecha } from '@/utils/fechas'
import { formatearMonto } from '@/utils/montos'

const TAMANO = 20
const CAMPOS = ['desde', 'hasta', 'metodo', 'estado', 'usuario_id']

const OPCIONES_METODO = Object.entries(METODOS).map(([valor, texto]) => ({
  valor,
  texto: `${valor} · ${texto}`,
}))
const OPCIONES_ESTADO = Object.entries(ESTADOS).map(([valor, texto]) => ({ valor, texto }))

const route = useRoute()
const router = useRouter()
const sesion = useSesionStore()

// Los filtros viven en la URL: el historial se puede recargar o compartir tal cual.
const filtros = reactive(Object.fromEntries(CAMPOS.map((campo) => [campo, ''])))
const pagina = ref(null)
const cargando = ref(true)
const error = ref('')
const usuarios = ref([])

const opcionesUsuario = computed(() =>
  usuarios.value.map((usuario) => ({ valor: String(usuario.id), texto: usuario.nombre })),
)
const totalPaginas = computed(() =>
  pagina.value ? Math.max(1, Math.ceil(pagina.value.total / pagina.value.tamano)) : 1,
)

async function cargar(consulta) {
  for (const campo of CAMPOS) filtros[campo] = consulta[campo] ?? ''
  cargando.value = true
  error.value = ''
  try {
    pagina.value = await listarAnalisis({
      ...Object.fromEntries(CAMPOS.map((campo) => [campo, consulta[campo]])),
      pagina: consulta.pagina ?? 1,
      tamano: TAMANO,
    })
  } catch (e) {
    error.value = e.message
  } finally {
    cargando.value = false
  }
}

function aplicar(numeroPagina = 1) {
  const consulta = Object.fromEntries(CAMPOS.filter((c) => filtros[c]).map((c) => [c, filtros[c]]))
  if (numeroPagina > 1) consulta.pagina = String(numeroPagina)
  router.push({ name: 'historial', query: consulta })
}

function limpiar() {
  for (const campo of CAMPOS) filtros[campo] = ''
  aplicar()
}

watch(() => route.query, cargar, { immediate: true })

if (sesion.esAdmin) {
  listarUsuarios()
    .then((lista) => (usuarios.value = lista))
    .catch(() => {})
}
</script>

<template>
  <section class="vista">
    <div class="pagina__encabezado">
      <div class="pagina__titulo">
        <h1>{{ sesion.esAdmin ? 'Historial general' : 'Mis valoraciones' }}</h1>
        <p v-if="pagina" class="pagina__contexto">
          {{ pagina.total }} {{ pagina.total === 1 ? 'valoración' : 'valoraciones' }}
        </p>
      </div>
    </div>

    <BaseCard compacta>
      <form class="filtros" @submit.prevent="aplicar()">
        <BaseInput v-model="filtros.desde" etiqueta="Desde" type="date" />
        <BaseInput v-model="filtros.hasta" etiqueta="Hasta" type="date" />
        <BaseSelect
          v-model="filtros.metodo"
          etiqueta="Método sugerido"
          :opciones="OPCIONES_METODO"
          placeholder="Todos"
        />
        <BaseSelect
          v-model="filtros.estado"
          etiqueta="Estado"
          :opciones="OPCIONES_ESTADO"
          placeholder="Todos"
        />
        <BaseSelect
          v-if="sesion.esAdmin"
          v-model="filtros.usuario_id"
          etiqueta="Usuario"
          :opciones="opcionesUsuario"
          placeholder="Todos"
        />
        <div class="filtros__acciones">
          <BaseButton type="submit">Filtrar</BaseButton>
          <BaseButton variante="secundario" @click="limpiar">Limpiar</BaseButton>
        </div>
      </form>
    </BaseCard>

    <p v-if="error" class="vista__error" role="alert">{{ error }}</p>
    <p v-else-if="cargando && !pagina" class="vista__estado">Cargando historial…</p>

    <BaseCard v-else-if="pagina" compacta>
      <p v-if="!pagina.elementos.length" class="vista__estado">
        No hay valoraciones con estos filtros.
        <RouterLink :to="{ name: 'nuevo-analisis' }">Crear una valoración</RouterLink>
      </p>
      <div v-else class="tabla">
        <table>
          <thead>
            <tr>
              <th scope="col">Fecha</th>
              <th scope="col">Análisis</th>
              <th v-if="sesion.esAdmin" scope="col">Usuario</th>
              <th scope="col">Estado</th>
              <th scope="col">Método</th>
              <th scope="col">Factura</th>
              <th scope="col" class="numero">Valor en aduana (MXN)</th>
              <th scope="col"><span class="oculto">Acciones</span></th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="analisis in pagina.elementos" :key="analisis.id">
              <td>{{ formatearFecha(analisis.creado_en) }}</td>
              <td>#{{ analisis.id }}</td>
              <td v-if="sesion.esAdmin">{{ analisis.usuario_nombre }}</td>
              <td>
                <span class="estado" :class="`estado--${analisis.estado}`">
                  {{ ESTADOS[analisis.estado] }}
                </span>
              </td>
              <td>{{ analisis.metodo_sugerido ?? '—' }}</td>
              <td>
                {{ formatearMonto(analisis.precio_total) }} {{ analisis.moneda }} ·
                {{ analisis.incoterm }}
              </td>
              <td class="numero">{{ formatearMonto(analisis.valor_aduana_mxn) }}</td>
              <td>
                <RouterLink :to="{ name: 'analisis', params: { id: analisis.id } }">
                  {{ analisis.estado === 'borrador' ? 'Continuar' : 'Ver' }}
                </RouterLink>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
      <nav v-if="totalPaginas > 1" class="paginacion" aria-label="Páginas del historial">
        <BaseButton
          variante="secundario"
          :disabled="pagina.pagina <= 1"
          @click="aplicar(pagina.pagina - 1)"
        >
          Anterior
        </BaseButton>
        <span>Página {{ pagina.pagina }} de {{ totalPaginas }}</span>
        <BaseButton
          variante="secundario"
          :disabled="pagina.pagina >= totalPaginas"
          @click="aplicar(pagina.pagina + 1)"
        >
          Siguiente
        </BaseButton>
      </nav>
    </BaseCard>
  </section>
</template>

<style scoped>
.vista {
  display: flex;
  flex-direction: column;
  gap: var(--espacio-6);
  max-width: 1200px;
}

.filtros {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(170px, 1fr));
  align-items: end;
  gap: var(--espacio-4);
}

.filtros__acciones {
  display: flex;
  gap: var(--espacio-2);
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

.numero {
  text-align: right;
}

.estado {
  padding: 2px var(--espacio-2);
  border-radius: 999px;
  font-size: 0.75rem;
  font-weight: 600;
}

.estado--completo {
  background: var(--color-menta-suave);
  color: var(--color-bosque);
}

.estado--borrador {
  background: #fef3c7;
  color: #92400e;
}

.paginacion {
  display: flex;
  align-items: center;
  justify-content: flex-end;
  gap: var(--espacio-3);
  margin-top: var(--espacio-4);
  font-size: 0.875rem;
}

.oculto {
  position: absolute;
  width: 1px;
  height: 1px;
  overflow: hidden;
  clip-path: inset(50%);
}

.vista__estado {
  color: var(--color-texto-suave);
}

.vista__error {
  padding: var(--espacio-2) var(--espacio-3);
  border-radius: var(--radio-control);
  background: #fef2f2;
  color: var(--color-error);
  font-size: 0.875rem;
}
</style>
