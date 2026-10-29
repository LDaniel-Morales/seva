<script setup>
import { computed, ref } from 'vue'
import { RouterLink } from 'vue-router'

import { obtenerResumen, obtenerVersionBase } from '@/api/estadisticas'
import BaseCard from '@/components/BaseCard.vue'
import EyebrowLabel from '@/components/EyebrowLabel.vue'
import DistribucionMetodos from '@/components/inicio/DistribucionMetodos.vue'
import { useSesionStore } from '@/stores/sesion'
import { ESTADOS, METODOS } from '@/utils/etiquetas'
import { formatearFecha } from '@/utils/fechas'

const sesion = useSesionStore()
const resumen = ref(null)
const version = ref(null)
const error = ref('')

const cifras = computed(() =>
  resumen.value
    ? [
        { clave: 'total', texto: 'Análisis', valor: resumen.value.total },
        { clave: 'completos', texto: 'Completos', valor: resumen.value.completos },
        { clave: 'borradores', texto: 'Borradores', valor: resumen.value.borradores },
      ]
    : [],
)

obtenerResumen()
  .then((datos) => (resumen.value = datos))
  .catch((e) => (error.value = e.message))
obtenerVersionBase()
  .then((datos) => (version.value = datos))
  .catch(() => {})
</script>

<template>
  <section class="inicio">
    <header class="inicio__encabezado">
      <div>
        <EyebrowLabel>Inicio</EyebrowLabel>
        <h1>Hola, {{ sesion.usuario?.nombre }}</h1>
        <p class="inicio__alcance">
          {{ sesion.esAdmin ? 'Resumen de todos los usuarios' : 'Resumen de tus análisis' }}
        </p>
      </div>
      <RouterLink :to="{ name: 'nuevo-analisis' }" class="inicio__nuevo">
        Nuevo análisis
      </RouterLink>
    </header>

    <p v-if="error" class="inicio__error" role="alert">{{ error }}</p>

    <template v-if="resumen">
      <div class="cifras">
        <BaseCard v-for="cifra in cifras" :key="cifra.clave" :eyebrow="cifra.texto">
          <p class="cifra">{{ cifra.valor }}</p>
        </BaseCard>
      </div>

      <div class="inicio__rejilla">
        <BaseCard eyebrow="Método sugerido" titulo="Análisis completos por método">
          <DistribucionMetodos :por-metodo="resumen.por_metodo" />
        </BaseCard>

        <BaseCard eyebrow="Actividad" titulo="Últimos análisis">
          <p v-if="!resumen.ultimos.length" class="inicio__vacio">
            Todavía no hay análisis. Empieza con uno nuevo.
          </p>
          <ul v-else class="ultimos">
            <li v-for="analisis in resumen.ultimos" :key="analisis.id">
              <RouterLink :to="{ name: 'analisis', params: { id: analisis.id } }">
                Análisis #{{ analisis.id }}
              </RouterLink>
              <span>
                {{ ESTADOS[analisis.estado] }}
                <template v-if="analisis.metodo_sugerido">
                  · Método {{ analisis.metodo_sugerido }} ({{ METODOS[analisis.metodo_sugerido] }})
                </template>
              </span>
              <small>
                {{ formatearFecha(analisis.creado_en) }}
                <template v-if="sesion.esAdmin"> · {{ analisis.usuario_nombre }}</template>
              </small>
            </li>
          </ul>
          <RouterLink :to="{ name: 'historial' }" class="ultimos__todos">
            Ver todo el historial
          </RouterLink>
        </BaseCard>
      </div>
    </template>
    <p v-else-if="!error" class="inicio__vacio">Cargando resumen…</p>

    <p v-if="version" class="inicio__version">
      Base de conocimiento v{{ version.version }} · {{ version.reglas }} reglas ·
      {{ version.estado }}
    </p>
  </section>
</template>

<style scoped>
.inicio {
  display: flex;
  flex-direction: column;
  gap: var(--espacio-6);
  max-width: 1100px;
}

.inicio__encabezado {
  display: flex;
  align-items: flex-end;
  justify-content: space-between;
  gap: var(--espacio-4);
  flex-wrap: wrap;
}

.inicio__alcance {
  color: var(--color-texto-suave);
}

.inicio__nuevo {
  padding: var(--espacio-3) var(--espacio-6);
  border-radius: var(--radio-control);
  background: var(--color-esmeralda);
  color: #fff;
  font-weight: 600;
  text-decoration: none;
}

.inicio__nuevo:hover {
  background: var(--color-bosque);
}

.cifras {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
  gap: var(--espacio-4);
}

.cifra {
  font-family: var(--fuente-titulos);
  font-size: 2.5rem;
  font-weight: 700;
  line-height: 1;
  color: var(--color-bosque);
}

.inicio__rejilla {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(340px, 1fr));
  gap: var(--espacio-4);
  align-items: start;
}

.ultimos {
  display: flex;
  flex-direction: column;
  gap: var(--espacio-3);
  margin: 0 0 var(--espacio-4);
  padding: 0;
  list-style: none;
  font-size: 0.875rem;
}

.ultimos li {
  display: flex;
  flex-direction: column;
  padding-bottom: var(--espacio-3);
  border-bottom: 1px solid var(--color-borde);
}

.ultimos a {
  font-weight: 600;
}

.ultimos small,
.inicio__vacio,
.inicio__version {
  color: var(--color-texto-suave);
}

.ultimos__todos {
  font-size: 0.875rem;
}

.inicio__version {
  font-size: 0.75rem;
}

.inicio__error {
  padding: var(--espacio-2) var(--espacio-3);
  border-radius: var(--radio-control);
  background: #fef2f2;
  color: var(--color-error);
  font-size: 0.875rem;
}
</style>
