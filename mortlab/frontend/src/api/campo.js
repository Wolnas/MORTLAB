import client from './client'

// Resumen (5 conteos) del dashboard de un campo.
export async function getResumenCampo(idRama) {
  const { data } = await client.get(`/campos/${idRama}/resumen`)
  return data
}

// Proyectos del campo donde el investigador autenticado está en el equipo.
export async function getMisProyectos(idRama) {
  const { data } = await client.get(`/campo/${idRama}/mis-proyectos`)
  return data
}

// Crea un proyecto nuevo (el creador entra como 'lider').
export async function crearProyecto(idRama, payload) {
  const { data } = await client.post(`/campo/${idRama}/proyecto`, payload)
  return data
}

// Invita a un investigador existente al equipo de un proyecto.
export async function invitarMiembro(idMetodo, idInvestigador) {
  const { data } = await client.post(`/proyecto/${idMetodo}/invitar`, {
    id_investigador: idInvestigador,
  })
  return data
}

// Eventos relacionados al campo.
export async function getEventosCampo(idRama) {
  const { data } = await client.get(`/campo/${idRama}/eventos`)
  return data
}

// Crea un evento en el campo (solo tutor/PI).
export async function crearEvento(idRama, payload) {
  const { data } = await client.post(`/campo/${idRama}/eventos`, payload)
  return data
}

// Foro de semilleros: proyectos de otros equipos.
export async function getForoCampo(idRama) {
  const { data } = await client.get(`/campo/${idRama}/foro`)
  return data
}

// Opiniones (Reviews) sobre un proyecto.
export async function getOpiniones(idMetodo) {
  const { data } = await client.get(`/proyecto/${idMetodo}/opiniones`)
  return data
}

// Deja un comentario en el foro. payload: { comentario, estado?, id_review_padre? }
export async function opinarProyecto(idMetodo, payload) {
  const { data } = await client.post(`/proyecto/${idMetodo}/opinar`, payload)
  return data
}

// Vota un comentario del foro: valor 1, -1 o 0 (quitar).
export async function votarReview(idReview, valor) {
  const { data } = await client.post(`/review/${idReview}/voto`, { valor })
  return data
}

// Bibliografía del campo (Fuentes). filtros: { busqueda, tipo }
export async function getFuentes(idRama, filtros = {}) {
  const params = {}
  if (filtros.busqueda) params.busqueda = filtros.busqueda
  if (filtros.tipo) params.tipo = filtros.tipo
  const { data } = await client.get(`/campo/${idRama}/fuentes`, { params })
  return data
}

// Agrega una fuente a la bibliografía del campo.
export async function crearFuente(idRama, payload) {
  const { data } = await client.post(`/campo/${idRama}/fuentes`, payload)
  return data
}
