import client from './client'

// Campos (ramas raíz) del investigador autenticado.
export async function getMisCampos() {
  const { data } = await client.get('/investigadores/me/campos')
  return data
}

// Ramas raíz disponibles (Biología, Informática).
export async function getRamasRaices() {
  const { data } = await client.get('/ramas/raices')
  return data
}

// Asigna una rama raíz al investigador autenticado.
export async function seleccionarCampo(idRama) {
  const { data } = await client.post('/investigadores/me/campos', {
    id_rama: idRama,
  })
  return data
}
