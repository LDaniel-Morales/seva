// Node 25+ define su propio localStorage (vacío sin --localstorage-file) y oculta el de jsdom.
// Se restituye el de jsdom para que las pruebas usen el almacenamiento del navegador simulado.
if (globalThis.jsdom) {
  for (const nombre of ['localStorage', 'sessionStorage']) {
    Object.defineProperty(globalThis, nombre, {
      value: globalThis.jsdom.window[nombre],
      configurable: true,
      writable: true,
    })
  }
}
