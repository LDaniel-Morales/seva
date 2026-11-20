<script setup>
import { ref, toRef, useId } from 'vue'

import { useFocoAtrapado } from '@/composables/useFocoAtrapado'

// Panel lateral derecho de 420 px con fondo oscurecido ("Nuevo usuario", "¿Qué significa esto?").
const props = defineProps({
  abierto: { type: Boolean, default: false },
  titulo: { type: String, required: true },
})

const emit = defineEmits(['cerrar'])

const panel = ref(null)
const id = useId()

useFocoAtrapado(panel, toRef(props, 'abierto'), () => emit('cerrar'))
</script>

<template>
  <Teleport to="body">
    <div v-if="abierto" class="panel-lateral">
      <div class="panel-lateral__fondo" @click="emit('cerrar')" />
      <aside
        ref="panel"
        class="panel-lateral__caja"
        role="dialog"
        aria-modal="true"
        :aria-labelledby="`${id}-titulo`"
        tabindex="-1"
      >
        <header class="panel-lateral__encabezado">
          <h2 :id="`${id}-titulo`" class="panel-lateral__titulo">{{ titulo }}</h2>
          <button
            type="button"
            class="panel-lateral__cerrar"
            aria-label="Cerrar"
            @click="emit('cerrar')"
          >
            <i class="ph-light ph-x" aria-hidden="true" />
          </button>
        </header>
        <div class="panel-lateral__contenido"><slot /></div>
        <footer v-if="$slots.pie" class="panel-lateral__pie"><slot name="pie" /></footer>
      </aside>
    </div>
  </Teleport>
</template>

<style scoped>
.panel-lateral {
  position: fixed;
  inset: 0;
  z-index: 50;
}

.panel-lateral__fondo {
  position: absolute;
  inset: 0;
  background: rgb(15 23 42 / 0.25);
}

.panel-lateral__caja {
  position: absolute;
  top: 0;
  right: 0;
  bottom: 0;
  display: flex;
  flex-direction: column;
  width: min(420px, 100%);
  border-left: 1px solid var(--border-1);
  background: var(--bg-surface);
}

.panel-lateral__caja:focus {
  outline: none;
}

.panel-lateral__encabezado {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: var(--space-4);
  padding: 22px 28px;
  border-bottom: 1px solid var(--border-1);
}

.panel-lateral__titulo {
  font-size: 19px;
  line-height: 1.3;
}

.panel-lateral__cerrar {
  display: grid;
  place-items: center;
  width: 36px;
  height: 36px;
  border: 0;
  border-radius: var(--radius-sm);
  background: transparent;
  color: var(--fg-1);
  font-size: 18px;
  cursor: pointer;
}

.panel-lateral__cerrar:hover {
  background: var(--seva-slate-100);
}

.panel-lateral__contenido {
  display: grid;
  flex: 1;
  align-content: start;
  gap: 18px;
  padding: 28px;
  overflow-y: auto;
}

.panel-lateral__pie {
  display: flex;
  justify-content: flex-end;
  gap: 10px;
  padding: 18px 28px;
  border-top: 1px solid var(--border-1);
}
</style>
