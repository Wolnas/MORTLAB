import client from './client'

// Papers publicados de TODOS los campos.
export async function getGlobalPapers() {
  const { data } = await client.get('/global/papers')
  return data
}

// Eventos de TODOS los campos.
export async function getGlobalEventos() {
  const { data } = await client.get('/global/eventos')
  return data
}
