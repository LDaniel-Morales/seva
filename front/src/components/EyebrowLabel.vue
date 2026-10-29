<!-- Etiqueta en mayúsculas espaciadas que encabeza secciones: "— CAPA 1 • APLICABILIDAD" -->
<template>
  <span class="eyebrow"><slot /></span>
</template>

<style scoped>
.eyebrow {
  display: inline-block;
  font-family: var(--fuente-titulos);
  font-size: 0.75rem;
  font-weight: 600;
  letter-spacing: 0.14em;
  text-transform: uppercase;
  color: var(--color-esmeralda);
}

.eyebrow::before {
  content: '— ';
}
</style>
