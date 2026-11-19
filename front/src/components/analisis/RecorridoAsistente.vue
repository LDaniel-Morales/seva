<script setup>
// Columna "Recorrido" del prototipo: filtros del método 1 y, si se descartó, los métodos 2 a 6.
// Lo ya contestado se puede abrir para corregirlo.
defineProps({
  grupos: { type: Array, required: true },
})
const emit = defineEmits(['corregir'])

const ESTADO = { actual: 'Pendiente' }
</script>

<template>
  <aside class="recorrido" aria-label="Recorrido">
    <p class="recorrido__titulo">Recorrido</p>
    <template v-for="(grupo, i) in grupos" :key="grupo.id">
      <p class="recorrido__grupo" :class="{ 'recorrido__grupo--siguiente': i > 0 }">
        {{ grupo.etiqueta }}
      </p>
      <button
        v-for="elemento in grupo.elementos"
        :key="elemento.id"
        type="button"
        class="paso"
        :class="[`paso--${elemento.estado}`, { 'paso--descarta': elemento.descarta }]"
        :disabled="elemento.estado !== 'respondido'"
        :aria-current="elemento.estado === 'actual' ? 'step' : undefined"
        :title="elemento.estado === 'respondido' ? 'Corregir esta respuesta' : undefined"
        @click="emit('corregir', elemento.hecho)"
      >
        <span class="paso__punto" aria-hidden="true" />
        <span class="mono paso__id">{{ elemento.id }}</span>
        <span class="paso__etiqueta">{{ elemento.etiqueta }}</span>
        <span class="paso__estado">{{ ESTADO[elemento.estado] ?? elemento.respuesta }}</span>
      </button>
    </template>
  </aside>
</template>

<style scoped>
.recorrido {
  display: grid;
  align-content: start;
  gap: 4px;
  padding-left: 28px;
  border-left: 1px solid var(--border-1);
}

.recorrido__titulo {
  margin-bottom: 8px;
  font: var(--weight-semibold) 15px var(--font-body);
}

.recorrido__grupo {
  padding: 0 0 6px;
  color: var(--fg-2);
  font: var(--weight-medium) 13px var(--font-body);
}

.recorrido__grupo--siguiente {
  padding-top: 18px;
}

.paso {
  display: grid;
  grid-template-columns: 8px 34px minmax(0, 1fr) auto;
  gap: 10px;
  align-items: center;
  width: calc(100% + 20px);
  margin: 0 -10px;
  padding: 9px 10px;
  border: 0;
  border-radius: var(--radius-sm);
  background: transparent;
  font-family: var(--font-body);
  text-align: left;
  cursor: pointer;
}

.paso:disabled {
  cursor: default;
}

.paso--respondido:hover {
  background: var(--seva-slate-100);
}

.paso__punto {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: var(--seva-slate-200);
}

.paso__id {
  color: var(--fg-2);
  font-size: 12px;
}

.paso__etiqueta {
  color: var(--fg-1);
  font-size: 14px;
}

.paso__estado {
  color: var(--fg-1);
  font-size: 12px;
  font-weight: var(--weight-semibold);
}

.paso--futuro .paso__etiqueta,
.paso--pendiente .paso__etiqueta {
  color: var(--fg-3);
}

.paso--actual {
  background: var(--seva-mint-50);
}

.paso--actual .paso__punto,
.paso--respondido .paso__punto {
  background: var(--seva-forest-900);
}

.paso--actual .paso__estado {
  color: var(--seva-emerald-700);
}

.paso--descarta .paso__punto {
  background: var(--seva-error-icon);
}

.paso--descarta .paso__estado {
  color: var(--seva-error-fg);
}
</style>
