import axios from 'axios'

export const API_BASE = import.meta.env.VITE_API_URL || 'http://localhost:8000'

// Convierte una ruta servida por el backend (/uploads/...) en URL absoluta.
export function mediaUrl(path) {
  if (!path) return ''
  return path.startsWith('http') ? path : `${API_BASE}${path}`
}

const client = axios.create({
  baseURL: API_BASE,
  headers: { 'Content-Type': 'application/json' },
})

// Adjunta el JWT (si existe) a cada petición.
client.interceptors.request.use((config) => {
  const token = localStorage.getItem('mortlab_token')
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

export default client
