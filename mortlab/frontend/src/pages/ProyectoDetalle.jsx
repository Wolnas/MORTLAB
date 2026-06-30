import { useEffect, useState } from 'react'
import { Navigate, useParams } from 'react-router-dom'
import { getCurrentUser, getToken } from '../api/auth'
import { mediaUrl } from '../api/client'
import {
  actualizarProyecto,
  crearDocumento,
  getCandidatos,
  getDocumentos,
  getProyecto,
  invitar,
} from '../api/proyecto'
import { subirArchivo } from '../api/uploads'
import CampoHeader from '../components/CampoHeader'
import './Campo.css'

const FASES = ['observacion', 'hipotesis', 'experimento', 'resultados', 'conclusion']
const ESTADOS = ['en_curso', 'pausado', 'completado']
const TIPOS_DOC = ['avance', 'documento', 'imagen', 'enlace', 'otro']

export default function ProyectoDetalle() {
  const { id_rama, id_metodo } = useParams()
  const [yo, setYo] = useState(null)
  const [proyecto, setProyecto] = useState(null)
  const [documentos, setDocumentos] = useState([])
  const [candidatos, setCandidatos] = useState([])
  const [error, setError] = useState('')

  // Estado de los formularios.
  const [invitado, setInvitado] = useState('')
  const [aviso, setAviso] = useState('')
  const [doc, setDoc] = useState({ titulo: '', descripcion: '', tipo: 'avance', url: '' })
  const [docFile, setDocFile] = useState(null)
  const [subiendo, setSubiendo] = useState(false)

  function cargar() {
    getProyecto(id_metodo)
      .then((p) => {
        setProyecto(p)
        return p
      })
      .then(() => {
        getDocumentos(id_metodo).then(setDocumentos).catch(() => {})
        getCandidatos(id_metodo).then(setCandidatos).catch(() => setCandidatos([]))
      })
      .catch((err) =>
        setError(err?.response?.data?.detail || 'No se pudo cargar el proyecto.'),
      )
  }

  useEffect(() => {
    getCurrentUser()
      .then((u) => setYo(u.id_investigador))
      .catch(() => {})
    cargar()
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [id_metodo])

  const soyMiembro =
    proyecto && yo != null && proyecto.equipo.some((m) => m.id_investigador === yo)

  async function handleInvitar(e) {
    e.preventDefault()
    if (!invitado) return
    setError('')
    setAviso('')
    try {
      await invitar(id_metodo, Number(invitado))
      setInvitado('')
      setAviso('Invitación enviada. El investigador la verá en su campana.')
      getCandidatos(id_metodo).then(setCandidatos).catch(() => {})
    } catch (err) {
      setError(err?.response?.data?.detail || 'No se pudo enviar la invitación.')
    }
  }

  async function handleFase(campo, valor) {
    try {
      const p = await actualizarProyecto(id_metodo, { [campo]: valor })
      setProyecto(p)
    } catch (err) {
      setError(err?.response?.data?.detail || 'No se pudo actualizar.')
    }
  }

  async function handleDocumento(e) {
    e.preventDefault()
    if (!doc.titulo.trim()) return
    setSubiendo(true)
    setError('')
    try {
      let archivo = null
      if (docFile) {
        const subido = await subirArchivo(docFile)
        archivo = subido.url
      }
      await crearDocumento(id_metodo, {
        titulo: doc.titulo,
        descripcion: doc.descripcion || null,
        tipo: doc.tipo,
        archivo,
        url: doc.url || null,
      })
      setDoc({ titulo: '', descripcion: '', tipo: 'avance', url: '' })
      setDocFile(null)
      getDocumentos(id_metodo).then(setDocumentos).catch(() => {})
    } catch (err) {
      setError(err?.response?.data?.detail || 'No se pudo guardar el documento.')
    } finally {
      setSubiendo(false)
    }
  }

  if (!getToken()) return <Navigate to="/login" replace />

  return (
    <div className="campo-screen">
      <CampoHeader nombreCampo="Proyecto" backTo={`/campo/${id_rama}/proyectos`} />

      <div className="campo-body">
        {error && <p className="campo-error">{error}</p>}

        {proyecto && (
          <>
            <h2 className="campo-section-title">{proyecto.titulo}</h2>
            {proyecto.descripcion && (
              <p className="campo-section-sub">{proyecto.descripcion}</p>
            )}

            <div className="campo-item-meta" style={{ marginBottom: 16 }}>
              <span className="campo-badge">Fase: {proyecto.fase_actual}</span>
              <span className="campo-badge">{proyecto.estado}</span>
            </div>

            {/* El líder avanza la fase/estado del método científico. */}
            {proyecto.soy_lider && (
              <div className="campo-form">
                <h3 className="campo-item-title">Avance del método científico</h3>
                <div className="papers-filtros" style={{ margin: 0 }}>
                  <label className="papers-filtro-fecha">
                    Fase actual
                    <select
                      className="campo-select"
                      value={proyecto.fase_actual}
                      onChange={(e) => handleFase('fase_actual', e.target.value)}
                    >
                      {FASES.map((f) => (
                        <option key={f} value={f}>{f}</option>
                      ))}
                    </select>
                  </label>
                  <label className="papers-filtro-fecha">
                    Estado
                    <select
                      className="campo-select"
                      value={proyecto.estado}
                      onChange={(e) => handleFase('estado', e.target.value)}
                    >
                      {ESTADOS.map((s) => (
                        <option key={s} value={s}>{s}</option>
                      ))}
                    </select>
                  </label>
                </div>
              </div>
            )}

            {/* Equipo + invitaciones */}
            <h3 className="campo-item-title" style={{ marginTop: 8 }}>Equipo</h3>
            <p className="campo-team" style={{ marginTop: 4 }}>
              {proyecto.equipo
                .map((m) => `${m.nombre_completo} (${m.rol_en_equipo})`)
                .join(', ')}
            </p>

            {soyMiembro && (
              <form className="campo-form" onSubmit={handleInvitar}>
                <h3 className="campo-item-title">Invitar miembro</h3>
                <p className="campo-muted" style={{ margin: 0 }}>
                  Solo investigadores de este grupo. Recibirán una invitación en su campana.
                </p>
                <select
                  className="campo-select"
                  value={invitado}
                  onChange={(e) => setInvitado(e.target.value)}
                >
                  <option value="">Elige un investigador…</option>
                  {candidatos.map((c) => (
                    <option key={c.id_investigador} value={c.id_investigador}>
                      {c.nombre_completo} · {c.rol}
                    </option>
                  ))}
                </select>
                <button type="submit" className="campo-btn" disabled={!invitado}>
                  Enviar invitación
                </button>
                {aviso && <p className="campo-muted" style={{ margin: 0 }}>{aviso}</p>}
              </form>
            )}

            {/* Espacio de documentos / datasets / avances */}
            <h3 className="campo-item-title" style={{ marginTop: 8 }}>
              Documentos y datasets
            </h3>
            <p className="campo-section-sub">
              Sube datasets, informes y avances del proyecto.
            </p>

            {soyMiembro && (
              <form className="campo-form" onSubmit={handleDocumento}>
                <input
                  className="campo-input"
                  placeholder="Título *"
                  value={doc.titulo}
                  onChange={(e) => setDoc({ ...doc, titulo: e.target.value })}
                  maxLength={300}
                  required
                />
                <textarea
                  className="campo-textarea"
                  placeholder="Descripción"
                  value={doc.descripcion}
                  onChange={(e) => setDoc({ ...doc, descripcion: e.target.value })}
                />
                <select
                  className="campo-select"
                  value={doc.tipo}
                  onChange={(e) => setDoc({ ...doc, tipo: e.target.value })}
                >
                  {TIPOS_DOC.map((t) => (
                    <option key={t} value={t}>{t}</option>
                  ))}
                </select>
                <label className="papers-filtro-fecha">
                  Archivo (cualquier tipo · máx. 25 MB)
                  <input
                    type="file"
                    className="campo-input"
                    onChange={(e) => setDocFile(e.target.files?.[0] || null)}
                  />
                </label>
                <input
                  className="campo-input"
                  placeholder="…o un enlace (Drive, GitHub, etc.)"
                  value={doc.url}
                  onChange={(e) => setDoc({ ...doc, url: e.target.value })}
                />
                <button type="submit" className="campo-btn" disabled={subiendo}>
                  {subiendo ? 'Guardando…' : 'Agregar documento'}
                </button>
              </form>
            )}

            {documentos.length === 0 && (
              <p className="campo-muted">Aún no hay documentos.</p>
            )}
            <div className="campo-list">
              {documentos.map((d) => (
                <article key={d.id_documento} className="campo-item">
                  <div className="papers-item-head">
                    <h3 className="campo-item-title">{d.titulo}</h3>
                    <span className="campo-badge">{d.tipo}</span>
                  </div>
                  {d.descripcion && (
                    <p className="campo-muted" style={{ margin: '4px 0' }}>{d.descripcion}</p>
                  )}
                  <div className="campo-item-meta">
                    {d.archivo && (
                      <a href={mediaUrl(d.archivo)} target="_blank" rel="noreferrer" className="campo-back">
                        Descargar archivo
                      </a>
                    )}
                    {d.url && (
                      <a href={d.url} target="_blank" rel="noreferrer" className="campo-back">
                        Abrir enlace
                      </a>
                    )}
                    {d.fecha_subida && <span>{d.fecha_subida.slice(0, 10)}</span>}
                  </div>
                </article>
              ))}
            </div>
          </>
        )}
      </div>
    </div>
  )
}
