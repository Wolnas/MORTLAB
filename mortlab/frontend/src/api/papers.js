import client from './client'

// Lista papers de un campo con filtros opcionales.
// filtros: { desde, hasta, estado, busqueda, orden }
export async function listarPapers(idRama, filtros = {}) {
  const params = {}
  if (filtros.desde) params.desde = filtros.desde
  if (filtros.hasta) params.hasta = filtros.hasta
  if (filtros.estado) params.estado = filtros.estado
  if (filtros.busqueda) params.busqueda = filtros.busqueda
  if (filtros.orden) params.orden = filtros.orden
  const { data } = await client.get(`/campo/${idRama}/papers`, { params })
  return data
}

// Sube un paper nuevo al campo.
export async function crearPaper(idRama, payload) {
  const { data } = await client.post(`/campo/${idRama}/papers`, payload)
  return data
}

// Detalle de un paper, con sus reviews si el usuario puede verlas.
export async function getPaper(idPaper) {
  const { data } = await client.get(`/papers/${idPaper}`)
  return data
}

// tutor/PI deja un dictamen (comentario + estado) sobre un paper.
export async function revisarPaper(idPaper, payload) {
  const { data } = await client.post(`/papers/${idPaper}/revisar`, payload)
  return data
}
