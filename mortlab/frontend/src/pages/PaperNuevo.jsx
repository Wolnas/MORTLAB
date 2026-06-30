import { useEffect, useState } from 'react'
import { Navigate, useNavigate, useParams } from 'react-router-dom'
import { getCurrentUser, getToken } from '../api/auth'
import { crearPaper } from '../api/papers'
import CampoHeader from '../components/CampoHeader'
import './Campo.css'

const ROLES_REVISORES = ['tutor', 'PI']

export default function PaperNuevo() {
  const { id_rama } = useParams()
  const navigate = useNavigate()
  const [rol, setRol] = useState(null)
  const [form, setForm] = useState({
    titulo: '',
    resumen: '',
    autores: '',
    doi: '',
    url: '',
    archivo: '',
    fecha_publicacion: '',
  })
  const [saving, setSaving] = useState(false)
  const [error, setError] = useState('')

  useEffect(() => {
    getCurrentUser()
      .then((u) => setRol(u.rol))
      .catch(() => {})
  }, [])

  const esRevisor = ROLES_REVISORES.includes(rol)
  const aviso = esRevisor
    ? 'Tu paper se publicará de inmediato.'
    : 'Tu paper quedará pendiente de revisión por un tutor o PI antes de publicarse.'

  function set(campo, valor) {
    setForm((f) => ({ ...f, [campo]: valor }))
  }

  async function handleSubmit(e) {
    e.preventDefault()
    if (!form.titulo.trim()) return
    setSaving(true)
    setError('')
    try {
      // Normaliza vacíos a null para los campos opcionales.
      const payload = {
        titulo: form.titulo,
        resumen: form.resumen || null,
        autores: form.autores || null,
        doi: form.doi || null,
        url: form.url || null,
        archivo: form.archivo || null,
        fecha_publicacion: form.fecha_publicacion || null,
      }
      const creado = await crearPaper(id_rama, payload)
      navigate(`/campo/${id_rama}/papers/${creado.id_paper}`)
    } catch (err) {
      setError(err?.response?.data?.detail || 'No se pudo subir el paper.')
    } finally {
      setSaving(false)
    }
  }

  if (!getToken()) return <Navigate to="/login" replace />

  return (
    <div className="campo-screen">
      <CampoHeader nombreCampo="Nuevo paper" backTo={`/campo/${id_rama}/papers`} />

      <div className="campo-body">
        <h2 className="campo-section-title">Nuevo paper</h2>
        <p className="campo-section-sub">Completa los datos de la investigación.</p>

        {rol && <div className="paper-aviso">{aviso}</div>}

        <form className="campo-form" onSubmit={handleSubmit}>
          <input
            className="campo-input"
            placeholder="Título *"
            value={form.titulo}
            onChange={(e) => set('titulo', e.target.value)}
            maxLength={300}
            required
          />
          <textarea
            className="campo-textarea"
            placeholder="Resumen"
            value={form.resumen}
            onChange={(e) => set('resumen', e.target.value)}
          />
          <input
            className="campo-input"
            placeholder="Autores"
            value={form.autores}
            onChange={(e) => set('autores', e.target.value)}
          />
          <input
            className="campo-input"
            placeholder="DOI"
            value={form.doi}
            onChange={(e) => set('doi', e.target.value)}
            maxLength={150}
          />
          <input
            className="campo-input"
            placeholder="URL"
            value={form.url}
            onChange={(e) => set('url', e.target.value)}
          />
          <input
            className="campo-input"
            placeholder="Archivo (ruta o nombre)"
            value={form.archivo}
            onChange={(e) => set('archivo', e.target.value)}
            maxLength={300}
          />
          <label className="papers-filtro-fecha">
            Fecha de publicación
            <input
              type="date"
              className="campo-input"
              value={form.fecha_publicacion}
              onChange={(e) => set('fecha_publicacion', e.target.value)}
            />
          </label>

          <div className="campo-row" style={{ marginBottom: 0 }}>
            <button
              type="button"
              className="campo-btn campo-btn-ghost"
              onClick={() => navigate(`/campo/${id_rama}/papers`)}
            >
              Cancelar
            </button>
            <button type="submit" className="campo-btn" disabled={saving}>
              {saving ? 'Subiendo…' : 'Subir paper'}
            </button>
          </div>
          {error && <p className="campo-error">{error}</p>}
        </form>
      </div>
    </div>
  )
}
