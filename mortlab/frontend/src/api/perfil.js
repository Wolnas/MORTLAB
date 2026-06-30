import client from './client'

// Perfil del investigador autenticado.
export async function getMiPerfil() {
  const { data } = await client.get('/investigadores/me/perfil')
  return data
}

// Perfil público de un investigador por id.
export async function getPerfil(idInvestigador) {
  const { data } = await client.get(`/investigadores/${idInvestigador}/perfil`)
  return data
}

// Actualiza el propio perfil: { bio?, foto_perfil?, cv_archivo? }
export async function actualizarPerfil(payload) {
  const { data } = await client.patch('/investigadores/me/perfil', payload)
  return data
}
