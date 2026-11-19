// Carga de PDF con pdf.js. Se importa bajo demanda para no cargar el visor en el resto de la app.
export const RUTA_LEY = `${import.meta.env.BASE_URL}ley/ley-aduanera.pdf`

export async function cargarPdf(url) {
  const [pdfjs, { default: urlTrabajador }] = await Promise.all([
    import('pdfjs-dist'),
    import('pdfjs-dist/build/pdf.worker.min.mjs?url'),
  ])
  pdfjs.GlobalWorkerOptions.workerSrc = urlTrabajador
  return pdfjs.getDocument(url).promise
}
