<script setup>
import { ref, toRef, useId } from 'vue'

import { useFocoAtrapado } from '@/composables/useFocoAtrapado'
import BaseButton from './BaseButton.vue'

// Diálogo de confirmación: título, texto opcional, "Cancelar" y la acción.
// Una acción destructiva (desactivar) va en rojo con "peligro".
const props = defineProps({
  abierto: { type: Boolean, default: false },
  titulo: { type: String, required: true },
  texto: { type: String, default: '' },
  accion: { type: String, required: true },
  peligro: { type: Boolean, default: false },
  ocupado: { type: Boolean, default: false },
})

const emit = defineEmits(['confirmar', 'cancelar'])

const caja = ref(null)
const id = useId()

useFocoAtrapado(caja, toRef(props, 'abierto'), () => emit('cancelar'))
</script>

<template>
  <Teleport to="body">
    <div v-if="abierto" class="dialogo">
      <div class="dialogo__fondo" @click="emit('cancelar')" />
      <div
        ref="caja"
        class="dialogo__caja"
        role="alertdialog"
        aria-modal="true"
        :aria-labelledby="`${id}-titulo`"
        :aria-describedby="texto ? `${id}-texto` : undefined"
        tabindex="-1"
      >
        <h2 :id="`${id}-titulo`" class="dialogo__titulo">{{ titulo }}</h2>
        <p v-if="texto" :id="`${id}-texto`" class="dialogo__texto">{{ texto }}</p>
        <slot />
        <div class="dialogo__acciones">
          <BaseButton variante="fantasma" tamano="sm" @click="emit('cancelar')"
            >Cancelar</BaseButton
          >
          <BaseButton
            :variante="peligro ? 'peligro' : 'primario'"
            tamano="sm"
            :disabled="ocupado"
            @click="emit('confirmar')"
          >
            {{ accion }}
          </BaseButton>
        </div>
      </div>
    </div>
  </Teleport>
</template>

<style scoped>
.dialogo {
  position: fixed;
  inset: 0;
  z-index: 60;
  display: grid;
  place-items: center;
  padding: var(--space-6);
}

.dialogo__fondo {
  position: absolute;
  inset: 0;
  background: rgb(15 23 42 / 0.35);
}

.dialogo__caja {
  position: relative;
  display: grid;
  gap: var(--space-3);
  width: min(440px, 100%);
  padding: 28px;
  border: 1px solid var(--border-1);
  border-radius: var(--radius-lg);
  background: var(--bg-surface);
  box-shadow: var(--shadow-raised);
}

.dialogo__caja:focus {
  outline: none;
}

.dialogo__titulo {
  font-size: 19px;
  line-height: 1.3;
}

.dialogo__texto {
  color: var(--fg-2);
  font-size: 15px;
}

.dialogo__acciones {
  display: flex;
  justify-content: flex-end;
  gap: 10px;
  margin-top: var(--space-3);
}
</style>
