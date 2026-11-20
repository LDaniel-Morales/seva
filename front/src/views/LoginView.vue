<script setup>
import { ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'

import logotipo from '@/assets/marca/seva-logotipo.png'
import BaseAlert from '@/components/BaseAlert.vue'
import BaseButton from '@/components/BaseButton.vue'
import BaseInput from '@/components/BaseInput.vue'
import { useSesionStore } from '@/stores/sesion'
import { inicioPara } from '@/utils/navegacion'

const sesion = useSesionStore()
const route = useRoute()
const router = useRouter()

const correo = ref('')
const contrasena = ref('')
const verContrasena = ref(false)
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
    <div class="login__tarjeta">
      <div class="login__marca">
        <img :src="logotipo" alt="SEVA" class="login__logotipo" />
        <p class="login__sistema">Sistema Experto de Valoración Aduanera</p>
      </div>
      <form class="login__formulario" @submit.prevent="ingresar">
        <BaseInput
          v-model="correo"
          etiqueta="Correo"
          type="email"
          autocomplete="username"
          required
        />
        <div class="login__contrasena">
          <BaseInput
            v-model="contrasena"
            etiqueta="Contraseña"
            :type="verContrasena ? 'text' : 'password'"
            autocomplete="current-password"
            required
          />
          <button
            type="button"
            class="login__ver"
            :aria-label="verContrasena ? 'Ocultar contraseña' : 'Mostrar contraseña'"
            @click="verContrasena = !verContrasena"
          >
            {{ verContrasena ? 'Ocultar' : 'Mostrar' }}
          </button>
        </div>
        <BaseAlert v-if="error" tono="error" :titulo="error" />
        <BaseButton type="submit" bloque :disabled="enviando">
          {{ enviando ? 'Verificando…' : 'Iniciar sesión' }}
        </BaseButton>
      </form>
    </div>
  </main>
</template>

<style scoped>
.login {
  display: flex;
  min-height: 100vh;
  padding: 48px 24px;
  background: var(--bg-page);
}

.login__tarjeta {
  display: grid;
  gap: 28px;
  width: min(420px, 100%);
  margin: auto;
  padding: 40px 40px 36px;
  border: 1px solid var(--border-1);
  border-radius: var(--radius-lg);
  background: var(--bg-surface);
}

.login__marca {
  display: grid;
  justify-items: center;
  gap: 14px;
  text-align: center;
}

.login__logotipo {
  display: block;
  width: 132px;
  height: auto;
}

.login__sistema {
  color: var(--fg-2);
  font-size: 14px;
}

.login__formulario {
  display: grid;
  gap: 18px;
}

.login__contrasena {
  position: relative;
}

.login__contrasena :deep(input) {
  padding-right: 84px;
}

/* El botón queda dentro del campo, a la derecha (la etiqueta mide 20 px de alto + 6 de espacio). */
.login__ver {
  position: absolute;
  top: 32px;
  right: 6px;
  height: 32px;
  padding: 0 10px;
  border: 0;
  border-radius: 6px;
  background: transparent;
  color: var(--seva-emerald-700);
  font: var(--weight-semibold) 13px var(--font-body);
  cursor: pointer;
}

.login__ver:hover {
  background: var(--seva-mint-50);
}
</style>
