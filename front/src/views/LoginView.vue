<script setup>
import { ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'

import BaseButton from '@/components/BaseButton.vue'
import BaseCard from '@/components/BaseCard.vue'
import BaseInput from '@/components/BaseInput.vue'
import { useSesionStore } from '@/stores/sesion'
import { inicioPara } from '@/utils/navegacion'

const sesion = useSesionStore()
const route = useRoute()
const router = useRouter()

const correo = ref('')
const contrasena = ref('')
const error = ref('')
const enviando = ref(false)

// Solo se acepta un redirect interno ("/historial"), nunca una URL externa ("//sitio").
function destinoSeguro() {
  const redirect = route.query.redirect
  return typeof redirect === 'string' && redirect.startsWith('/') && !redirect.startsWith('//')
    ? redirect
    : inicioPara(sesion.usuario?.rol)
}

async function ingresar() {
  error.value = ''
  enviando.value = true
  try {
    await sesion.iniciarSesion(correo.value, contrasena.value)
    await router.push(destinoSeguro())
  } catch (e) {
    error.value = e.message
  } finally {
    enviando.value = false
  }
}
</script>

<template>
  <main class="login">
    <div class="login__marca">
      <span class="login__nombre">SEVA</span>
      <span class="login__descripcion">Sistema Experto de Valoración Aduanera</span>
    </div>
    <BaseCard class="login__tarjeta">
      <form class="login__formulario" @submit.prevent="ingresar">
        <BaseInput
          v-model="correo"
          etiqueta="Correo"
          type="email"
          autocomplete="username"
          required
        />
        <BaseInput
          v-model="contrasena"
          etiqueta="Contraseña"
          type="password"
          autocomplete="current-password"
          required
        />
        <p v-if="error" class="login__error" role="alert">{{ error }}</p>
        <BaseButton type="submit" :disabled="enviando">
          {{ enviando ? 'Ingresando…' : 'Ingresar' }}
        </BaseButton>
      </form>
    </BaseCard>
  </main>
</template>

<style scoped>
.login {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: var(--espacio-6);
  min-height: 100vh;
  padding: var(--espacio-4);
}

.login__marca {
  display: flex;
  flex-direction: column;
  align-items: center;
  text-align: center;
}

.login__nombre {
  font-family: var(--fuente-titulos);
  font-size: 2.25rem;
  font-weight: 700;
  letter-spacing: 0.04em;
  color: var(--color-bosque);
}

.login__descripcion {
  font-size: 0.75rem;
  letter-spacing: 0.14em;
  text-transform: uppercase;
  color: var(--color-esmeralda);
}

.login__tarjeta {
  width: 100%;
  max-width: 400px;
}

.login__formulario {
  display: flex;
  flex-direction: column;
  gap: var(--espacio-4);
}

.login__error {
  padding: var(--espacio-2) var(--espacio-3);
  border-radius: var(--radio-control);
  background: #fef2f2;
  color: var(--color-error);
  font-size: 0.875rem;
}
</style>
