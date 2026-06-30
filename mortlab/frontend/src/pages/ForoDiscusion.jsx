import { useEffect, useState } from 'react'
import { Navigate, useLocation, useNavigate, useParams } from 'react-router-dom'
import { getToken } from '../api/auth'
import { getOpiniones, opinarProyecto, votarReview } from '../api/campo'
import CampoHeader from '../components/CampoHeader'
import './Campo.css'

// Una fila de comentario con votos y botón de responder.
function Comentario({ c, respuestas, idRama, onVotar, onResponder }) {
  const navigate = useNavigate()
  const [abrirResp, setAbrirResp] = useState(false)
  const [texto, setTexto] = useState('')

  async function enviar(e) {
    e.preventDefault()
    if (!texto.trim()) return
    await onResponder(texto, c.id_review)
    setTexto('')
    setAbrirResp(false)
  }

  return (
    <div className="foro-comentario">
      <div className="foro-votos">
        <button
          type="button"
          className={`foro-voto ${c.mi_voto === 1 ? 'is-on' : ''}`}
          onClick={() => onVotar(c, c.mi_voto === 1 ? 0 : 1)}
          aria-label="A favor"
        >
          ▲
        </button>
        <span className="foro-voto-num">{c.votos}</span>
        <button
          type="button"
          className={`foro-voto ${c.mi_voto === -1 ? 'is-on' : ''}`}
          onClick={() => onVotar(c, c.mi_voto === -1 ? 0 : -1)}
          aria-label="En contra"
        >
          ▼
        </button>
      </div>

      <div className="foro-comentario-cuerpo">
        <p className="foro-comentario-meta">
          <button
            type="button"
            className="foro-autor"
            onClick={() => navigate(`/perfil/${c.id_investigador}`)}
          >
            {c.autor}
          </button>
          {c.estado !== 'pendiente' && <span className="campo-badge">{c.estado}</span>}
          {c.fecha && <span className="foro-fecha">{c.fecha.slice(0, 10)}</span>}
        </p>
        <p className="foro-comentario-texto">{c.comentario}</p>
        <button
          type="button"
          className="foro-responder"
          onClick={() => setAbrirResp((v) => !v)}
        >
          Responder
        </button>

        {abrirResp && (
          <form className="foro-reply-form" onSubmit={enviar}>
            <textarea
              className="campo-textarea"
              placeholder="Tu respuesta…"
              value={texto}
              onChange={(e) => setTexto(e.target.value)}
            />
            <button type="submit" className="campo-btn">Responder</button>
          </form>
        )}

        {respuestas.length > 0 && (
          <div className="foro-respuestas">
            {respuestas.map((r) => (
              <Comentario
                key={r.id_review}
                c={r}
                respuestas={[]}
                idRama={idRama}
                onVotar={onVotar}
                onResponder={onResponder}
              />
            ))}
          </div>
        )}
      </div>
    </div>
  )
}

export default function ForoDiscusion() {
  const { id_rama, id_metodo } = useParams()
  const { state } = useLocation()
  const [comentarios, setComentarios] = useState([])
  const [nuevo, setNuevo] = useState('')
  const [error, setError] = useState('')

  function cargar() {
    getOpiniones(id_metodo)
      .then(setComentarios)
      .catch((err) => setError(err?.response?.data?.detail || 'No se pudo cargar.'))
  }

  useEffect(() => {
    cargar()
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [id_metodo])

  async function comentar(e) {
    e.preventDefault()
    if (!nuevo.trim()) return
    setError('')
    try {
      await opinarProyecto(id_metodo, { comentario: nuevo, estado: 'pendiente' })
      setNuevo('')
      cargar()
    } catch (err) {
      setError(err?.response?.data?.detail || 'No se pudo publicar tu comentario.')
    }
  }

  async function responder(texto, idPadre) {
    await opinarProyecto(id_metodo, {
      comentario: texto,
      estado: 'pendiente',
      id_review_padre: idPadre,
    })
    cargar()
  }

  async function votar(c, valor) {
    try {
      const res = await votarReview(c.id_review, valor)
      setComentarios((prev) =>
        prev.map((x) =>
          x.id_review === c.id_review
            ? { ...x, votos: res.votos, mi_voto: res.mi_voto }
            : x,
        ),
      )
    } catch (err) {
      setError(err?.response?.data?.detail || 'No se pudo votar.')
    }
  }

  if (!getToken()) return <Navigate to="/login" replace />

  const tops = comentarios.filter((c) => c.id_review_padre == null)
  const repliesDe = (id) => comentarios.filter((c) => c.id_review_padre === id)

  return (
    <div className="campo-screen">
      <CampoHeader nombreCampo="Foro · discusión" backTo={`/campo/${id_rama}/foro`} />

      <div className="campo-body">
        <h2 className="campo-section-title">{state?.titulo || 'Proyecto'}</h2>
        <div className="campo-item-meta" style={{ marginBottom: 16 }}>
          {state?.fase_actual && <span className="campo-badge">Fase: {state.fase_actual}</span>}
          {state?.equipo?.length > 0 && <span>Equipo: {state.equipo.join(', ')}</span>}
        </div>

        <form className="campo-form" onSubmit={comentar}>
          <textarea
            className="campo-textarea"
            placeholder="Comparte tu opinión sobre este proyecto…"
            value={nuevo}
            onChange={(e) => setNuevo(e.target.value)}
          />
          <button type="submit" className="campo-btn">Publicar</button>
          {error && <p className="campo-error">{error}</p>}
        </form>

        {tops.length === 0 && <p className="campo-muted">Sé el primero en comentar.</p>}

        <div className="foro-hilo">
          {tops.map((c) => (
            <Comentario
              key={c.id_review}
              c={c}
              respuestas={repliesDe(c.id_review)}
              idRama={id_rama}
              onVotar={votar}
              onResponder={responder}
            />
          ))}
        </div>
      </div>
    </div>
  )
}
