import { useEffect, useState } from 'react'
import { Navigate, useNavigate } from 'react-router-dom'
import { getToken } from '../api/auth'
import { getGlobalEventos, getGlobalPapers } from '../api/global'
import CampoHeader from '../components/CampoHeader'
import EventoCard from '../components/EventoCard'
import './Campo.css'

// Vista global: papers publicados y eventos de TODOS los campos.
export default function Global() {
  const navigate = useNavigate()
  const [papers, setPapers] = useState(null)
  const [eventos, setEventos] = useState(null)
  const [error, setError] = useState('')

  useEffect(() => {
    getGlobalPapers()
      .then(setPapers)
      .catch((err) => setError(err?.response?.data?.detail || 'No se pudo cargar.'))
    getGlobalEventos()
      .then(setEventos)
      .catch(() => {})
  }, [])

  if (!getToken()) return <Navigate to="/login" replace />

  return (
    <div className="campo-screen">
      <CampoHeader nombreCampo="Explorar todo" backTo="/" />

      <div className="campo-body">
        {error && <p className="campo-error">{error}</p>}

        <h2 className="campo-section-title">Eventos</h2>
        <p className="campo-section-sub">Eventos de todos los campos del laboratorio.</p>
        {eventos && eventos.length === 0 && (
          <p className="campo-muted">Aún no hay eventos.</p>
        )}
        <div className="campo-list" style={{ marginBottom: 32 }}>
          {(eventos || []).map((ev) => (
            <EventoCard key={ev.id_evento} evento={ev} />
          ))}
        </div>

        <h2 className="campo-section-title">Papers</h2>
        <p className="campo-section-sub">Investigaciones publicadas de todos los campos.</p>
        {papers && papers.length === 0 && (
          <p className="campo-muted">Aún no hay papers publicados.</p>
        )}
        <div className="campo-list">
          {(papers || []).map((p) => (
            <article
              key={p.id_paper}
              className="campo-item papers-item"
              onClick={() => navigate(`/campo/${p.id_rama}/papers/${p.id_paper}`)}
            >
              <h3 className="campo-item-title">{p.titulo}</h3>
              <div className="campo-item-meta">
                {p.autores && <span>{p.autores}</span>}
                {p.fecha_publicacion && <span>{p.fecha_publicacion}</span>}
              </div>
            </article>
          ))}
        </div>
      </div>
    </div>
  )
}
