import client from './client'

const TOKEN_KEY = 'mortlab_token'

export async function login(email, password) {
  const { data } = await client.post('/auth/login', { email, password })
  if (data?.access_token) {
    localStorage.setItem(TOKEN_KEY, data.access_token)
  }
  return data
}

export async function register(payload) {
  const { data } = await client.post('/auth/register', payload)
  if (data?.access_token) {
    localStorage.setItem(TOKEN_KEY, data.access_token)
  }
  return data
}

export async function loginWithGoogle(credential) {
  const { data } = await client.post('/auth/google', { credential })
  if (data?.access_token) {
    localStorage.setItem(TOKEN_KEY, data.access_token)
  }
  return data
}

export async function getCurrentUser() {
  const { data } = await client.get('/auth/me')
  return data
}

export function logout() {
  localStorage.removeItem(TOKEN_KEY)
}

export function getToken() {
  return localStorage.getItem(TOKEN_KEY)
}
