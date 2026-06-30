import { useEffect, useState } from 'react'
import { Navigate, useNavigate, useParams } from 'react-router-dom'
import { getCurrentUser, getToken } from '../api/auth'
import { listarPapers } from '../api/papers'
import CampoHeader from '../components/CampoHeader'
import EstadoPaper from '../components/EstadoPaper'
import './Campo.css'

const ROLES_REVISORES = ['tutor', 'PI']

export default function CampoPapers() {
  const { id_rama } = useParams()
  const navigate = useNavigate()
  const [papers, setPapers] = useState(null)
  const [rol, setRol] = useState(null)
  const [error, setError] = useState('')

  // Filtros (estado controlado de la barra superior).
  const [busqueda, setBusqueda] = useState('')
  const [desde, setDesde] = useState('')
  const [hasta, setHasta] = useState('')
  const [orden, setOrden] = useState('mas_reciente')
  const [estado, setEstado] = useState('')

  const esRevisor = ROLES_REVISORES.includes(rol)

  function cargar(filtros) {
    listarPapers(id_rama, filtros)
      .then(setPapers)
      .catch((err) =>
        setError(err?.response?.data?.detail || 'No se pudieron cargar los papers.'),
      )
  }

  useEffect(() => {
    getCurrentUser()
      .then((u) => setRol(u.rol))
      .catch(() => {})
    cargar({ orden: 'mas_reciente' })
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [id_rama])

  function aplicar(e) {
    e.preventDefault()
    cargar({ busqueda, desde, hasta, orden, estado: esRevisor ? estado : '' })
  }

  function limpiar() {
    setBusqueda('')
    setDesde('')
    setHasta('')
    setOrden('mas_reciente')
    setEstado('')
    cargar({ orden: 'mas_reciente' })
  }

  if (!getToken()) return <Navigate to="/login" replace />

  return (
    <div className="campo-screen">
      <CampoHeader nombreCampo="Papers" backTo={`/campo/${id_rama}`} />

      <div className="campo-body">
        <div className="campo-row">
          <div>
            <h2 className="campo-section-title">Papers</h2>
            <p className="campo-section-sub">Investigaciones formales del campo.</p>
          </div>
          <button
            type="button"
            className="campo-btn"
            onClick={() => navigate(`/campo/${id_rama}/papers/nuevo`)}
          >
            Nuevo paper
          </button>
        </div>

        <form className="papers-filtros" onSubmit={aplicar}>
          <input
            className="campo-input"
            placeholder="Buscar por título o autores…"
            value={busqueda}
            onChange={(e) => setBusqueda(e.target.value)}
          />
          <label className="papers-filtro-fecha">
            Desde
            <input
              type="date"
              className="campo-input"
              value={desde}
              onChange={(e) => setDesde(e.target.value)}
            />
          </label>
          <label className="papers-filtro-fecha">
            Hasta
            <input
              type="date"
              className="campo-input"
              value={hasta}
              onChange={(e) => setHasta(e.target.value)}
            />
          </label>
          <select
            className="campo-select"
            value={orden}
            onChange={(e) => setOrden(e.target.value)}
          >
            <option value="mas_reciente">Más reciente</option>
            <option value="mas_antiguo">Más antiguo</option>
          </select>
          {esRevisor && (
            <select
              className="campo-select"
              value={estado}
              onChange={(e) => setEstado(e.target.value)}
            >
              <option value="">Todos los estados</option>
              <option value="publicado">Publicados</option>
              <option value="pendiente">Pendientes</option>
              <option value="rechazado">Rechazados</option>
            </select>
          )}
          <div className="papers-filtro-acciones">
            <button type="submit" className="campo-btn">
              Buscar
            </button>
            <button
              type="button"
              className="campo-btn campo-btn-ghost"
              onClick={limpiar}
            >
              Limpiar
            </button>
          </div>
        </form>

        {error && <p className="campo-error">{error}</p>}
        {papers && papers.length === 0 && (
          <p className="campo-muted">No se encontraron papers con esos criterios.</p>
        )}

        <div className="campo-list">
          {(papers || []).map((p) => (
            <article
              key={p.id_paper}
              className="campo-item papers-item"
              onClick={() => navigate(`/campo/${id_rama}/papers/${p.id_paper}`)}
            >
              <div className="papers-item-head">
                <h3 className="campo-item-title">{p.titulo}</h3>
                <EstadoPaper estado={p.estado_publicacion} />
              </div>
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
