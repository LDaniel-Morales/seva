<script setup>
import { computed, ref } from 'vue'
import { RouterLink } from 'vue-router'

import { obtenerResumen } from '@/api/estadisticas'
import BaseAlert from '@/components/BaseAlert.vue'
import DistribucionMetodos from '@/components/inicio/DistribucionMetodos.vue'
import { useSesionStore } from '@/stores/sesion'
import { ESTADOS, METODOS } from '@/utils/etiquetas'
import { formatearFecha } from '@/utils/fechas'

const sesion = useSesionStore()
const resumen = ref(null)
const error = ref('')

const cifras = computed(() =>
  resumen.value
    ? [
        { clave: 'total', texto: 'Valoraciones', valor: resumen.value.total },
        { clave: 'completos', texto: 'Concluidas', valor: resumen.value.completos },
        { clave: 'borradores', texto: 'Borradores', valor: resumen.value.borradores },
      ]
    : [],
)

obtenerResumen()
  .then((datos) => (resumen.value = datos))
  .catch((e) => (error.value = e.message))
</script>

<template>
  <section>
    <div class="pagina__encabezado">
      <div class="pagina__titulo">
        <h1>Hola, {{ sesion.usuario?.nombre }}</h1>
        <p v-if="sesion.esAdmin" class="pagina__contexto">Valoraciones de todos los agentes.</p>
      </div>
      <RouterLink :to="{ name: 'nuevo-analisis' }" class="inicio__nuevo">
        Nueva valoración
      </RouterLink>
    </div>

    <BaseAlert v-if="error" tono="error" :titulo="error" />

    <template v-if="resumen">
      <dl class="cifras">
        <div v-for="cifra in cifras" :key="cifra.clave" class="cifras__dato">
          <dt>{{ cifra.texto }}</dt>
          <dd class="cifra">{{ cifra.valor }}</dd>
        </div>
      </dl>

      <div class="inicio__rejilla">
        <section>
          <h2 class="inicio__seccion">Concluidas por método</h2>
          <DistribucionMetodos :por-metodo="resumen.por_metodo" />
        </section>

        <section>
          <h2 class="inicio__seccion">Últimas valoraciones</h2>
          <p v-if="!resumen.ultimos.length" class="inicio__vacio">Aún no hay valoraciones.</p>
          <ul v-else class="ultimos">
            <li v-for="analisis in resumen.ultimos" :key="analisis.id">
              <RouterLink
                :to="{ name: 'analisis', params: { id: analisis.id } }"
                class="mono ultimos__folio"
              >
                {{ analisis.folio ?? `Análisis #${analisis.id}` }}
              </RouterLink>
              <span class="ultimos__metodo">
                {{
                  analisis.metodo_sugerido
                    ? `Método ${analisis.metodo_sugerido}, ${METODOS[analisis.metodo_sugerido]}`
                    : 'Pendiente'
                }}
              </span>
              <span class="ultimos__detalle">
                {{ ESTADOS[analisis.estado] }} · {{ formatearFecha(analisis.creado_en) }}
                <template v-if="sesion.esAdmin"> · {{ analisis.usuario_nombre }}</template>
              </span>
            </li>
          </ul>
        </section>
      </div>
    </template>
    <p v-else-if="!error" class="inicio__vacio">Cargando…</p>
  </section>
</template>

<style scoped>
.inicio__nuevo {
  display: inline-flex;
  align-items: center;
  height: 42px;
  padding: 0 18px;
  border-radius: var(--radius-sm);
  background: var(--seva-forest-900);
  color: #fff;
  font: var(--weight-semibold) 14px var(--font-body);
  text-decoration: none;
  white-space: nowrap;
}

.inicio__nuevo:hover {
  background: var(--seva-forest-800);
  color: #fff;
}

.cifras {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  margin: 0 0 40px;
  border-top: 1px solid var(--border-1);
  border-bottom: 1px solid var(--border-1);
}

.cifras__dato {
  display: grid;
  gap: 4px;
  padding: 20px 24px;
}

.cifras__dato + .cifras__dato {
  border-left: 1px solid var(--border-1);
}

.cifras dt {
  color: var(--fg-2);
  font-size: 14px;
}

.cifra {
  margin: 0;
  color: var(--seva-forest-900);
  font: var(--weight-bold) 30px/1.1 var(--font-display);
  font-variant-numeric: tabular-nums;
}

.inicio__rejilla {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 56px;
  align-items: start;
}

.inicio__seccion {
  margin-bottom: 14px;
  font-size: 18px;
  letter-spacing: -0.01em;
}

.ultimos {
  margin: 0;
  padding: 0;
  border-top: 1px solid var(--border-1);
  list-style: none;
}

.ultimos li {
  display: grid;
  grid-template-columns: 136px minmax(0, 1fr);
  gap: 2px var(--space-4);
  padding: 12px 0;
  border-bottom: 1px solid var(--border-1);
  font-size: 14px;
}

.ultimos__folio {
  grid-row: span 2;
  color: var(--seva-forest-900);
  font-size: 13px;
  font-weight: var(--weight-semibold);
  text-decoration: none;
}

.ultimos__detalle,
.inicio__vacio {
  color: var(--fg-2);
  font-size: 13px;
}

@media (max-width: 1100px) {
  .inicio__rejilla {
    grid-template-columns: 1fr;
    gap: 40px;
  }
}
</style>
