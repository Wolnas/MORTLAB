import { useEffect, useState } from 'react'
import { Navigate, useNavigate, useParams } from 'react-router-dom'
import { getToken } from '../api/auth'
import { getForoCampo } from '../api/campo'
import CampoHeader from '../components/CampoHeader'
import './Campo.css'

export default function CampoForo() {
  const { id_rama } = useParams()
  const navigate = useNavigate()
  const [proyectos, setProyectos] = useState(null)
  const [error, setError] = useState('')

  useEffect(() => {
    getForoCampo(id_rama)
      .then(setProyectos)
      .catch((err) =>
        setError(err?.response?.data?.detail || 'No se pudo cargar el foro.'),
      )
  }, [id_rama])

  if (!getToken()) return <Navigate to="/login" replace />

  function abrir(p) {
    // Pasa la info básica del proyecto a la pantalla de discusión.
    navigate(`/campo/${id_rama}/foro/${p.id_metodo}`, {
      state: { titulo: p.titulo, fase_actual: p.fase_actual, equipo: p.equipo },
    })
  }

  return (
    <div className="campo-screen">
      <CampoHeader nombreCampo="Foro de semilleros" backTo={`/campo/${id_rama}`} />

      <div className="campo-body">
        <h2 className="campo-section-title">Foro de semilleros</h2>
        <p className="campo-section-sub">
          Proyectos de otros equipos. Entra para comentar, responder y votar.
        </p>

        {error && <p className="campo-error">{error}</p>}
        {proyectos && proyectos.length === 0 && (
          <p className="campo-muted">No hay proyectos de otros equipos por ahora.</p>
        )}

        <div className="campo-list">
          {(proyectos || []).map((p) => (
            <article
              key={p.id_metodo}
              className="campo-item papers-item"
              onClick={() => abrir(p)}
            >
              <h3 className="campo-item-title">{p.titulo}</h3>
              <div className="campo-item-meta">
                <span className="campo-badge">Fase: {p.fase_actual}</span>
                <span className="campo-badge">{p.estado}</span>
              </div>
              <p className="campo-team">Equipo: {p.equipo.join(', ') || '—'}</p>
            </article>
          ))}
        </div>
      </div>
    </div>
  )
}
