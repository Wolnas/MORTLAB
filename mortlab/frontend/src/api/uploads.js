import client from './client'

// Sube una imagen al backend y devuelve su ruta pública ({ url: '/uploads/...' }).
export async function subirImagen(file) {
  const fd = new FormData()
  fd.append('archivo', file)
  // Content-Type en undefined => axios fija multipart/form-data con boundary.
  const { data } = await client.post('/uploads/imagen', fd, {
    headers: { 'Content-Type': undefined },
  })
  return data.url
}

// Sube un archivo de cualquier tipo (dataset, informe…). Devuelve { url, nombre }.
export async function subirArchivo(file) {
  const fd = new FormData()
  fd.append('archivo', file)
  const { data } = await client.post('/uploads/archivo', fd, {
    headers: { 'Content-Type': undefined },
  })
  return data
}
