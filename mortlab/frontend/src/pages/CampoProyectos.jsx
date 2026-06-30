import { useEffect, useState } from 'react'
import { Navigate, useNavigate, useParams } from 'react-router-dom'
import { getToken } from '../api/auth'
import { crearProyecto, getMisProyectos } from '../api/campo'
import CampoHeader from '../components/CampoHeader'
import './Campo.css'

export default function CampoProyectos() {
  const { id_rama } = useParams()
  const navigate = useNavigate()
  const [proyectos, setProyectos] = useState(null)
  const [showForm, setShowForm] = useState(false)
  const [titulo, setTitulo] = useState('')
  const [descripcion, setDescripcion] = useState('')
  const [saving, setSaving] = useState(false)
  const [error, setError] = useState('')

  function cargar() {
    getMisProyectos(id_rama)
      .then(setProyectos)
      .catch((err) =>
        setError(err?.response?.data?.detail || 'No se pudieron cargar tus proyectos.'),
      )
  }

  useEffect(() => {
    cargar()
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [id_rama])

  async function handleCrear(e) {
    e.preventDefault()
    if (!titulo.trim()) return
    setSaving(true)
    setError('')
    try {
      await crearProyecto(id_rama, { titulo, descripcion: descripcion || null })
      setTitulo('')
      setDescripcion('')
      setShowForm(false)
      cargar()
    } catch (err) {
      setError(err?.response?.data?.detail || 'No se pudo crear el proyecto.')
    } finally {
      setSaving(false)
    }
  }

  if (!getToken()) return <Navigate to="/login" replace />

  const sinProyectos = proyectos && proyectos.length === 0

  return (
    <div className="campo-screen">
      <CampoHeader nombreCampo="Mis proyectos" backTo={`/campo/${id_rama}`} />

      <div className="campo-body">
        <div className="campo-row">
          <div>
            <h2 className="campo-section-title">Mis proyectos</h2>
            <p className="campo-section-sub">Tu ficha y equipo en este campo.</p>
          </div>
          {!showForm && (
            <button type="button" className="campo-btn" onClick={() => setShowForm(true)}>
              Nuevo proyecto
            </button>
          )}
        </div>

        {error && <p className="campo-error">{error}</p>}

        {showForm && (
          <form className="campo-form" onSubmit={handleCrear}>
            <input
              className="campo-input"
              placeholder="Título del proyecto"
              value={titulo}
              onChange={(e) => setTitulo(e.target.value)}
              maxLength={300}
              required
            />
            <textarea
              className="campo-textarea"
              placeholder="Descripción (opcional)"
              value={descripcion}
              onChange={(e) => setDescripcion(e.target.value)}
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
                {saving ? 'Creando…' : 'Crear proyecto'}
              </button>
            </div>
          </form>
        )}

        {sinProyectos && !showForm && (
          <p className="campo-muted">
            Aún no formas parte de ningún proyecto en este campo. Crea el primero.
          </p>
        )}

        <div className="campo-list">
          {(proyectos || []).map((p) => (
            <article
              key={p.id_metodo}
              className="campo-item papers-item"
              onClick={() => navigate(`/campo/${id_rama}/proyectos/${p.id_metodo}`)}
            >
              <h3 className="campo-item-title">{p.titulo}</h3>
              <div className="campo-item-meta">
                <span className="campo-badge">Fase: {p.fase_actual}</span>
                <span className="campo-badge">{p.estado}</span>
              </div>
              {p.descripcion && (
                <p className="campo-muted" style={{ margin: '8px 0 0' }}>
                  {p.descripcion}
                </p>
              )}
              <p className="campo-team">
                Equipo:{' '}
                {p.equipo
                  .map((m) => `${m.nombre_completo} (${m.rol_en_equipo})`)
                  .join(', ')}
              </p>
            </article>
          ))}
        </div>
      </div>
    </div>
  )
}
