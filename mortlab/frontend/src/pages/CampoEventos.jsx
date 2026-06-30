import { useEffect, useState } from 'react'
import { Navigate, useParams } from 'react-router-dom'
import { getCurrentUser, getToken } from '../api/auth'
import { crearEvento, getEventosCampo } from '../api/campo'
import { subirImagen } from '../api/uploads'
import CampoHeader from '../components/CampoHeader'
import EventoCard from '../components/EventoCard'
import './Campo.css'

const ROLES_REVISORES = ['tutor', 'PI']
const TIPOS = ['congreso', 'seminario', 'conferencia', 'taller', 'otro']

const FORM_VACIO = {
  nombre: '',
  tipo: 'otro',
  lugar: '',
  fecha_inicio: '',
  fecha_fin: '',
  url: '',
  descripcion: '',
}

export default function CampoEventos() {
  const { id_rama } = useParams()
  const [eventos, setEventos] = useState(null)
  const [rol, setRol] = useState(null)
  const [showForm, setShowForm] = useState(false)
  const [form, setForm] = useState(FORM_VACIO)
  const [fotoFile, setFotoFile] = useState(null)
  const [saving, setSaving] = useState(false)
  const [error, setError] = useState('')

  const esRevisor = ROLES_REVISORES.includes(rol)

  function cargar() {
    getEventosCampo(id_rama)
      .then(setEventos)
      .catch((err) =>
        setError(err?.response?.data?.detail || 'No se pudieron cargar los eventos.'),
      )
  }

  useEffect(() => {
    getCurrentUser()
      .then((u) => setRol(u.rol))
      .catch(() => {})
    cargar()
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [id_rama])

  function set(campo, valor) {
    setForm((f) => ({ ...f, [campo]: valor }))
  }

  async function handleCrear(e) {
    e.preventDefault()
    if (!form.nombre.trim()) return
    setSaving(true)
    setError('')
    try {
      // Si hay imagen, se sube primero y se guarda su ruta en el evento.
      const foto = fotoFile ? await subirImagen(fotoFile) : null
      await crearEvento(id_rama, {
        nombre: form.nombre,
        tipo: form.tipo,
        lugar: form.lugar || null,
        fecha_inicio: form.fecha_inicio || null,
        fecha_fin: form.fecha_fin || null,
        url: form.url || null,
        foto,
        descripcion: form.descripcion || null,
      })
      setForm(FORM_VACIO)
      setFotoFile(null)
      setShowForm(false)
      cargar()
    } catch (err) {
      setError(err?.response?.data?.detail || 'No se pudo crear el evento.')
    } finally {
      setSaving(false)
    }
  }

  if (!getToken()) return <Navigate to="/login" replace />

  return (
    <div className="campo-screen">
      <CampoHeader nombreCampo="Eventos" backTo={`/campo/${id_rama}`} />

      <div className="campo-body">
        <div className="campo-row">
          <div>
            <h2 className="campo-section-title">Eventos</h2>
            <p className="campo-section-sub">Congresos y conferencias del campo.</p>
          </div>
          {/* Solo tutor/PI pueden crear; el resto solo visualiza. */}
          {esRevisor && !showForm && (
            <button type="button" className="campo-btn" onClick={() => setShowForm(true)}>
              Crear evento
            </button>
          )}
        </div>

        {error && <p className="campo-error">{error}</p>}

        {showForm && (
          <form className="campo-form" onSubmit={handleCrear}>
            <input
              className="campo-input"
              placeholder="Nombre del evento *"
              value={form.nombre}
              onChange={(e) => set('nombre', e.target.value)}
              maxLength={300}
              required
            />
            <select
              className="campo-select"
              value={form.tipo}
              onChange={(e) => set('tipo', e.target.value)}
            >
              {TIPOS.map((t) => (
                <option key={t} value={t}>
                  {t}
                </option>
              ))}
            </select>
            <input
              className="campo-input"
              placeholder="Lugar"
              value={form.lugar}
              onChange={(e) => set('lugar', e.target.value)}
              maxLength={200}
            />
            <div className="papers-filtros" style={{ margin: 0 }}>
              <label className="papers-filtro-fecha">
                Inicio
                <input
                  type="date"
                  className="campo-input"
                  value={form.fecha_inicio}
                  onChange={(e) => set('fecha_inicio', e.target.value)}
                />
              </label>
              <label className="papers-filtro-fecha">
                Fin
                <input
                  type="date"
                  className="campo-input"
                  value={form.fecha_fin}
                  onChange={(e) => set('fecha_fin', e.target.value)}
                />
              </label>
            </div>
            <input
              className="campo-input"
              placeholder="URL"
              value={form.url}
              onChange={(e) => set('url', e.target.value)}
            />
            <label className="papers-filtro-fecha">
              Foto del evento (JPG, PNG, WEBP o GIF · máx. 5 MB)
              <input
                type="file"
                accept="image/*"
                className="campo-input"
                onChange={(e) => setFotoFile(e.target.files?.[0] || null)}
              />
            </label>
            <textarea
              className="campo-textarea"
              placeholder="Descripción"
              value={form.descripcion}
              onChange={(e) => set('descripcion', e.target.value)}
            />
            <div className="campo-row" style={{ marginBottom: 0 }}>
              <button
                type="button"
                className="campo-btn campo-btn-ghost"
                onClick={() => setShowForm(false)}
              >
                Cancelar
              </button>
              <button type="submit" className="campo-btn" disabled={saving}>
                {saving ? 'Creando…' : 'Crear evento'}
              </button>
            </div>
          </form>
        )}

        {eventos && eventos.length === 0 && (
          <p className="campo-muted">No hay eventos relacionados a este campo.</p>
        )}

        <div className="campo-list">
          {(eventos || []).map((ev) => (
            <EventoCard key={ev.id_evento} evento={ev} />
          ))}
        </div>
      </div>
    </div>
  )
}
