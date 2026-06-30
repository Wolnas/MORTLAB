import { useEffect, useState } from 'react'
import { Navigate, useParams } from 'react-router-dom'
import { getCurrentUser, getToken } from '../api/auth'
import { getPaper, revisarPaper } from '../api/papers'
import CampoHeader from '../components/CampoHeader'
import EstadoPaper from '../components/EstadoPaper'
import './Campo.css'

const VEREDICTOS = [
  { value: 'aprobado', label: 'Aprobado' },
  { value: 'con_observaciones', label: 'Con observaciones' },
  { value: 'rechazado', label: 'Rechazado' },
]

export default function PaperDetalle() {
  const { id_rama, id_paper } = useParams()
  const [paper, setPaper] = useState(null)
  const [yo, setYo] = useState(null)
  const [comentario, setComentario] = useState('')
  const [veredicto, setVeredicto] = useState('aprobado')
  const [saving, setSaving] = useState(false)
  const [error, setError] = useState('')

  useEffect(() => {
    getCurrentUser()
      .then((u) => setYo(u.id_investigador))
      .catch(() => {})
    getPaper(id_paper)
      .then(setPaper)
      .catch((err) =>
        setError(err?.response?.data?.detail || 'No se pudo cargar el paper.'),
      )
  }, [id_paper])

  async function handleRevisar(e) {
    e.preventDefault()
    setSaving(true)
    setError('')
    try {
      const actualizado = await revisarPaper(id_paper, {
        comentario: comentario || null,
        estado: veredicto,
      })
      setPaper(actualizado)
      setComentario('')
    } catch (err) {
      setError(err?.response?.data?.detail || 'No se pudo registrar tu revisión.')
    } finally {
      setSaving(false)
    }
  }

  if (!getToken()) return <Navigate to="/login" replace />

  const esAutor = paper && yo === paper.id_investigador
  // Motivo de rechazo: comentario de la review 'rechazado' (la más reciente va primero).
  const motivoRechazo =
    paper?.estado_publicacion === 'rechazado'
      ? paper.reviews.find((r) => r.estado === 'rechazado')?.comentario
      : null

  return (
    <div className="campo-screen">
      <CampoHeader nombreCampo="Detalle del paper" backTo={`/campo/${id_rama}/papers`} />

      <div className="campo-body">
        {error && <p className="campo-error">{error}</p>}

        {paper && (
          <>
            <div className="papers-item-head">
              <h2 className="campo-section-title">{paper.titulo}</h2>
              <EstadoPaper estado={paper.estado_publicacion} />
            </div>

            <div className="campo-item-meta" style={{ marginBottom: 16 }}>
              {paper.autores && <span>{paper.autores}</span>}
              {paper.fecha_publicacion && <span>Publicado: {paper.fecha_publicacion}</span>}
              {paper.doi && <span>DOI: {paper.doi}</span>}
            </div>

            {paper.resumen && <p className="paper-resumen">{paper.resumen}</p>}

            <div className="campo-item-meta" style={{ margin: '12px 0' }}>
              {paper.url && (
                <a href={paper.url} target="_blank" rel="noreferrer" className="campo-back">
                  Ver enlace
                </a>
              )}
              {paper.archivo && <span>Archivo: {paper.archivo}</span>}
            </div>

            {/* Autor de un paper rechazado: ve el motivo. */}
            {esAutor && motivoRechazo && (
              <div className="paper-rechazo">
                <strong>Motivo del rechazo:</strong> {motivoRechazo}
              </div>
            )}

            {/* tutor/PI sobre un paper pendiente: formulario de dictamen. */}
            {paper.puede_revisar && (
              <form className="campo-form" onSubmit={handleRevisar} style={{ marginTop: 18 }}>
                <h3 className="campo-item-title">Dejar revisión</h3>
                <textarea
                  className="campo-textarea"
                  placeholder="Comentario para el autor"
                  value={comentario}
                  onChange={(e) => setComentario(e.target.value)}
                />
                <select
                  className="campo-select"
                  value={veredicto}
                  onChange={(e) => setVeredicto(e.target.value)}
                >
                  {VEREDICTOS.map((v) => (
                    <option key={v.value} value={v.value}>
                      {v.label}
                    </option>
                  ))}
                </select>
                <button type="submit" className="campo-btn" disabled={saving}>
                  {saving ? 'Enviando…' : 'Registrar revisión'}
                </button>
              </form>
            )}

            {/* Historial de reviews (solo si el usuario puede verlas). */}
            {paper.reviews.length > 0 && (
              <div style={{ marginTop: 20 }}>
                <h3 className="campo-item-title">Revisiones</h3>
                {paper.reviews.map((r) => (
                  <div key={r.id_review} className="campo-opinion">
                    <div className="campo-opinion-head">
                      <span>{r.autor}</span>
                      <span className="campo-badge">{r.estado}</span>
                    </div>
                    <p className="campo-opinion-text">{r.comentario}</p>
                  </div>
                ))}
              </div>
            )}
          </>
        )}
      </div>
    </div>
  )
}
