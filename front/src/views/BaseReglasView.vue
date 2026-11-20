<script setup>
import { computed, ref } from 'vue'

import { obtenerPreguntas } from '@/api/conocimiento'
import BaseAlert from '@/components/BaseAlert.vue'
import BaseTabs from '@/components/BaseTabs.vue'
import CitaLey from '@/components/CitaLey.vue'
import { FUNDAMENTO_METODO, METODOS } from '@/utils/etiquetas'
import { GRUPOS_INCOTERM } from '@/utils/incoterms'
import { GRUPOS } from '@/utils/recorrido'

// Base de reglas (prototipo): cómo decide SEVA, explicado para el agente y para el evaluador.
// Las preguntas, su fundamento y las reglas que las usan vienen de la API (base de conocimiento);
// aquí solo hay texto de apoyo, no lógica de valoración.
const pestanas = [
  { id: 'decide', texto: 'Cómo decide' },
  { id: 'metodo1', texto: 'Método 1' },
  { id: 'cascada', texto: 'Métodos 2 a 6' },
  { id: 'calculo', texto: 'Cálculo' },
]
const pestana = ref('decide')

const CAPAS = [
  {
    numero: 1,
    titulo: 'Aplicabilidad',
    texto:
      'SEVA pregunta si el precio de la factura es confiable (filtros F0 a F5). Si no lo es, prueba los métodos 2 a 6 en orden.',
  },
  {
    numero: 2,
    titulo: 'Cálculo',
    texto:
      'Si aplica el método 1, suma los incrementables, resta los no integrables y convierte a pesos.',
  },
]

const CUANDO = {
  1: 'El precio de la factura, si pasa los seis filtros.',
  2: 'El valor aceptado de mercancías iguales.',
  3: 'El valor aceptado de mercancías equivalentes.',
  4: 'El precio de reventa en México, menos gastos y utilidad.',
  5: 'Los costos de producción más gastos y utilidad.',
  6: 'Los métodos anteriores con flexibilidad razonable.',
}

const PARTES_CALCULO = [
  {
    titulo: 'Incrementables',
    cita: 'Art. 65 LA',
    texto:
      'Lo que falta en la factura: comisiones de venta, envases y embalajes, fletes y seguros hasta México, regalías y aportaciones del comprador.',
  },
  {
    titulo: 'No integrables',
    cita: 'Art. 66 LA',
    texto:
      'Lo que sobra en la factura, si viene desglosado: montaje o asistencia técnica posterior, transporte dentro de México e impuestos mexicanos.',
  },
  {
    titulo: 'Tipo de cambio',
    cita: 'Art. 56 LA',
    texto:
      'Se convierte a pesos con el tipo de cambio publicado en el DOF, que captura el agente (SP-04).',
  },
]

const catalogo = ref(null)
const error = ref('')
obtenerPreguntas()
  .then((lista) => (catalogo.value = Object.fromEntries(lista.map((p) => [p.hecho, p]))))
  .catch((e) => (error.value = e.message))

const grupo = (id) => GRUPOS.find((g) => g.id === id)

const filtros = computed(() =>
  grupo('M1').elementos.map((elemento) => {
    const pregunta = catalogo.value?.[elemento.hechos[0]]
    // Reglas del filtro (C1-F0-…) que usan cualquiera de sus preguntas.
    const reglas = elemento.hechos
      .flatMap((hecho) => catalogo.value?.[hecho]?.reglas ?? [])
      .filter((regla, i, todas) => todas.findIndex((r) => r.id === regla.id) === i)
      .filter((regla) => regla.id.startsWith(`${elemento.regla}-`))
    return {
      id: elemento.id,
      pregunta: pregunta?.texto ?? elemento.etiqueta,
      ayuda: pregunta?.ayuda?.simple ?? '',
      cita: pregunta?.ayuda?.articulo ?? '',
      reglas,
    }
  }),
)

const cascada = computed(() =>
  grupo('CM')
    .elementos.filter((elemento) => elemento.id !== 'INV')
    .map((elemento) => {
      const metodo = Number(elemento.id.slice(1))
      const pregunta = catalogo.value?.[elemento.hechos[0]]
      return {
        metodo,
        nombre: METODOS[metodo],
        pregunta: pregunta?.texto ?? elemento.etiqueta,
        cita: FUNDAMENTO_METODO[metodo],
      }
    }),
)
</script>

<template>
  <section>
    <div class="pagina__encabezado">
      <div class="pagina__titulo">
        <h1>Base de reglas</h1>
        <p class="pagina__contexto">
          Cómo decide SEVA el método de valoración y el valor en aduana.
        </p>
      </div>
    </div>

    <BaseTabs v-model="pestana" :pestanas="pestanas" etiqueta="Base de reglas">
      <template #default="{ activa }">
        <div v-if="activa === 'decide'" class="decide">
          <div class="decide__texto">
            <p class="intro">
              El valor en aduana es la base en pesos sobre la que se calculan los impuestos de una
              importación. La ley establece seis métodos en un orden estricto y solo se pasa al
              siguiente cuando el anterior no puede aplicarse (<CitaLey cita="Art. 71 LA" />).
            </p>
            <div class="lineas">
              <div v-for="capa in CAPAS" :key="capa.numero" class="capa">
                <span class="capa__numero">{{ capa.numero }}</span>
                <div class="capa__texto">
                  <span class="capa__titulo">{{ capa.titulo }}</span>
                  <span class="suave">{{ capa.texto }}</span>
                </div>
              </div>
            </div>
          </div>
          <div class="decide__metodos">
            <h2 class="subtitulo">Orden de los métodos</h2>
            <ol class="lineas metodos">
              <li v-for="n in [1, 2, 3, 4, 5, 6]" :key="n">
                <span class="mono acento">{{ n }}</span>
                <span class="metodos__texto">
                  <strong>{{ METODOS[n] }}</strong>
                  <span class="suave">{{ CUANDO[n] }}</span>
                </span>
                <CitaLey :cita="FUNDAMENTO_METODO[n]" />
              </li>
            </ol>
          </div>
        </div>

        <div v-else-if="activa === 'metodo1'" class="bloque">
          <p class="suave guia">
            El método 1 aplica si la operación pasa los seis filtros. Si cualquiera falla, el precio
            de la factura no es confiable y SEVA continúa con el método 2.
          </p>
          <BaseAlert v-if="error" tono="error" :titulo="error" />
          <div v-else class="tabla">
            <table aria-label="Filtros del método 1">
              <thead>
                <tr>
                  <th scope="col">Filtro</th>
                  <th scope="col">Pregunta</th>
                  <th scope="col">Fundamento</th>
                  <th scope="col">Reglas</th>
                </tr>
              </thead>
              <tbody>
                <tr v-for="filtro in filtros" :key="filtro.id">
                  <td class="mono acento">{{ filtro.id }}</td>
                  <td>
                    <span class="filtro__pregunta">{{ filtro.pregunta }}</span>
                    <span v-if="filtro.ayuda" class="suave filtro__ayuda">{{ filtro.ayuda }}</span>
                  </td>
                  <td><CitaLey :cita="filtro.cita" /></td>
                  <td>
                    <ul class="reglas">
                      <li v-for="regla in filtro.reglas" :key="regla.id" :title="regla.explicacion">
                        <span class="mono suave">{{ regla.id }}</span> {{ regla.nombre }}
                      </li>
                    </ul>
                  </td>
                </tr>
              </tbody>
            </table>
          </div>
        </div>

        <div v-else-if="activa === 'cascada'" class="bloque">
          <p class="suave guia">
            Si se descarta el método 1, SEVA prueba los métodos en orden. En cada uno pregunta si
            existe la información que el método necesita.
          </p>
          <ol class="lineas cascada">
            <li v-for="paso in cascada" :key="paso.metodo">
              <span class="cascada__numero">{{ paso.metodo }}</span>
              <strong>{{ paso.nombre }}</strong>
              <span class="suave">{{ paso.pregunta }}</span>
              <CitaLey :cita="paso.cita" />
            </li>
            <li>
              <span class="cascada__numero">6</span>
              <strong>{{ METODOS[6] }}</strong>
              <span class="suave">
                Si ningún método anterior aplica, se usan con flexibilidad razonable. Están
                prohibidos los valores mínimos o arbitrarios y el precio en el mercado del país
                exportador, entre otros.
              </span>
              <CitaLey :cita="FUNDAMENTO_METODO[6]" />
            </li>
          </ol>
          <p class="guia">
            A petición del importador, el método 5 puede aplicarse antes que el 4 (<CitaLey
              cita="Art. 71 LA"
            />). SEVA lo pregunta antes de evaluar el método 4.
          </p>
        </div>

        <div v-else-if="activa === 'calculo'" class="bloque calculo">
          <p class="formula">
            Valor en aduana = (Precio pagado + Incrementables − No integrables) × Tipo de cambio
          </p>
          <div class="partes">
            <div v-for="parte in PARTES_CALCULO" :key="parte.titulo" class="parte">
              <div class="parte__encabezado">
                <h2 class="subtitulo">{{ parte.titulo }}</h2>
                <CitaLey :cita="parte.cita" />
              </div>
              <p class="suave">{{ parte.texto }}</p>
            </div>
          </div>
          <div class="bloque">
            <h2 class="subtitulo">Flete y seguro según el Incoterm</h2>
            <div class="tabla">
              <table aria-label="Flete y seguro según el Incoterm">
                <thead>
                  <tr>
                    <th scope="col">Incoterm</th>
                    <th scope="col">El precio ya incluye</th>
                    <th scope="col">Incrementables a sumar</th>
                  </tr>
                </thead>
                <tbody>
                  <tr v-for="g in GRUPOS_INCOTERM" :key="g.incoterms[0]">
                    <td class="mono">{{ g.incoterms.join(', ') }}</td>
                    <td class="suave">{{ g.incluye }}</td>
                    <td>{{ g.sumar }}</td>
                  </tr>
                </tbody>
              </table>
            </div>
          </div>
        </div>
      </template>
    </BaseTabs>
  </section>
</template>

<style scoped>
.suave {
  color: var(--fg-2);
}

.acento {
  color: var(--seva-emerald-700);
  font-weight: var(--weight-semibold);
}

.subtitulo {
  font-size: 18px;
}

.lineas {
  display: grid;
  margin: 0;
  padding: 0;
  border-top: 1px solid var(--border-1);
  list-style: none;
}

.decide {
  display: grid;
  grid-template-columns: minmax(0, 1fr) minmax(0, 1fr);
  gap: 64px;
  align-items: start;
}

.decide__texto {
  display: grid;
  gap: 28px;
}

.intro {
  font-size: 17px;
  line-height: 1.6;
}

.capa {
  display: grid;
  grid-template-columns: 40px minmax(0, 1fr);
  gap: 14px;
  padding: 18px 0;
  border-bottom: 1px solid var(--border-1);
}

.capa__numero {
  color: var(--seva-emerald-700);
  font: var(--weight-bold) 22px var(--font-display);
}

.capa__texto {
  display: grid;
  gap: 4px;
}

.capa__titulo {
  font: var(--weight-bold) 17px var(--font-display);
}

.decide__metodos {
  display: grid;
  gap: 12px;
}

.metodos li {
  display: grid;
  grid-template-columns: 28px minmax(0, 1fr) auto;
  gap: 12px;
  align-items: baseline;
  padding: 13px 0;
  border-bottom: 1px solid var(--border-1);
}

.metodos__texto {
  display: grid;
  gap: 2px;
}

.metodos__texto .suave {
  font-size: 14px;
}

.bloque {
  display: grid;
  gap: 20px;
}

.guia {
  max-width: 760px;
  font-size: 16px;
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
}

td {
  padding: 14px 16px;
  border-top: 1px solid var(--border-1);
  vertical-align: baseline;
}

.filtro__pregunta {
  display: block;
  font-size: 15px;
}

.filtro__ayuda {
  display: block;
  margin-top: 3px;
  font-size: 13px;
}

.reglas {
  display: grid;
  min-width: 220px;
  gap: 4px;
  margin: 0;
  padding: 0;
  list-style: none;
  font-size: 13px;
}

.reglas .mono {
  font-size: 12px;
}

.cascada li {
  display: grid;
  grid-template-columns: 40px 260px minmax(0, 1fr) auto;
  gap: 20px;
  align-items: baseline;
  padding: 16px 0;
  border-bottom: 1px solid var(--border-1);
}

.cascada__numero {
  color: var(--seva-emerald-700);
  font: var(--weight-bold) 20px var(--font-display);
}

.calculo {
  gap: 36px;
}

.formula {
  padding: 20px 0;
  border-top: 1px solid var(--border-1);
  border-bottom: 1px solid var(--border-1);
  color: var(--seva-forest-900);
  font: var(--weight-semibold) 20px/1.4 var(--font-display);
}

.partes {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 40px;
}

.parte {
  display: grid;
  align-content: start;
  gap: 10px;
}

.parte__encabezado {
  display: flex;
  align-items: baseline;
  justify-content: space-between;
  gap: 12px;
}

.parte p {
  font-size: 14px;
}

@media (max-width: 1000px) {
  .decide,
  .partes {
    grid-template-columns: minmax(0, 1fr);
    gap: 32px;
  }

  .cascada li {
    grid-template-columns: 32px minmax(0, 1fr);
  }
}
</style>
