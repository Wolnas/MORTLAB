import client from './client'

// --- Detalle y actualización ---
export async function getProyecto(idMetodo) {
  const { data } = await client.get(`/proyecto/${idMetodo}`)
  return data
}

export async function actualizarProyecto(idMetodo, payload) {
  const { data } = await client.patch(`/proyecto/${idMetodo}`, payload)
  return data
}

// --- Invitaciones ---
export async function getCandidatos(idMetodo) {
  const { data } = await client.get(`/proyecto/${idMetodo}/candidatos`)
  return data
}

export async function invitar(idMetodo, idInvestigador) {
  const { data } = await client.post(`/proyecto/${idMetodo}/invitar`, {
    id_investigador: idInvestigador,
  })
  return data
}

export async function getInvitaciones() {
  const { data } = await client.get('/invitaciones')
  return data
}

export async function aceptarInvitacion(idInvitacion) {
  const { data } = await client.post(`/invitaciones/${idInvitacion}/aceptar`)
  return data
}

export async function rechazarInvitacion(idInvitacion) {
  const { data } = await client.post(`/invitaciones/${idInvitacion}/rechazar`)
  return data
}

// --- Documentos / datasets / avances ---
export async function getDocumentos(idMetodo) {
  const { data } = await client.get(`/proyecto/${idMetodo}/documentos`)
  return data
}

export async function crearDocumento(idMetodo, payload) {
  const { data } = await client.post(`/proyecto/${idMetodo}/documentos`, payload)
  return data
}
