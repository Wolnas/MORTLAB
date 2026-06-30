import { useEffect, useState } from 'react'
import { Navigate, useParams } from 'react-router-dom'
import { getToken } from '../api/auth'
import { mediaUrl } from '../api/client'
import { actualizarPerfil, getPerfil } from '../api/perfil'
import { subirArchivo, subirImagen } from '../api/uploads'
import CampoHeader from '../components/CampoHeader'
import './Campo.css'

export default function Perfil() {
  const { id_investigador } = useParams()
  const [perfil, setPerfil] = useState(null)
  const [editando, setEditando] = useState(false)
  const [bio, setBio] = useState('')
  const [guardando, setGuardando] = useState(false)
  const [error, setError] = useState('')

  function cargar() {
    getPerfil(id_investigador)
      .then((p) => {
        setPerfil(p)
        setBio(p.bio || '')
      })
      .catch((err) => setError(err?.response?.data?.detail || 'No se pudo cargar el perfil.'))
  }

  useEffect(() => {
    cargar()
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [id_investigador])

  async function subirFoto(e) {
    const file = e.target.files?.[0]
    if (!file) return
    setError('')
    try {
      const url = await subirImagen(file)
      const p = await actualizarPerfil({ foto_perfil: url })
      setPerfil(p)
    } catch (err) {
      setError(err?.response?.data?.detail || 'No se pudo subir la foto.')
    }
  }

  async function subirCV(e) {
    const file = e.target.files?.[0]
    if (!file) return
    setError('')
    try {
      const { url } = await subirArchivo(file)
      const p = await actualizarPerfil({ cv_archivo: url })
      setPerfil(p)
    } catch (err) {
      setError(err?.response?.data?.detail || 'No se pudo subir el CV.')
    }
  }

  async function guardarBio() {
    setGuardando(true)
    setError('')
    try {
      const p = await actualizarPerfil({ bio })
      setPerfil(p)
      setEditando(false)
    } catch (err) {
      setError(err?.response?.data?.detail || 'No se pudo guardar.')
    } finally {
      setGuardando(false)
    }
  }

  if (!getToken()) return <Navigate to="/login" replace />

  return (
    <div className="campo-screen">
      <CampoHeader nombreCampo="Perfil" backTo="/" />

      <div className="campo-body">
        {error && <p className="campo-error">{error}</p>}

        {perfil && (
          <>
            <div className="perfil-cabecera">
              <div className="perfil-foto-wrap">
                {perfil.foto_perfil ? (
                  <img className="perfil-foto" src={mediaUrl(perfil.foto_perfil)} alt={perfil.nombre} />
                ) : (
                  <div className="perfil-foto perfil-foto--vacia">
                    {perfil.nombre?.[0]}{perfil.apellido?.[0]}
                  </div>
                )}
                {perfil.es_mio && (
                  <label className="perfil-cambiar-foto">
                    Cambiar foto
                    <input type="file" accept="image/*" hidden onChange={subirFoto} />
                  </label>
                )}
              </div>

              <div>
                <h2 className="campo-section-title" style={{ margin: 0 }}>
                  {perfil.nombre} {perfil.apellido}
                </h2>
                <div className="campo-item-meta" style={{ marginTop: 6 }}>
                  <span className="campo-badge">{perfil.rol}</span>
                  {perfil.institucion && <span>{perfil.institucion}</span>}
                </div>
                {perfil.campos?.length > 0 && (
                  <p className="campo-muted" style={{ margin: '6px 0 0' }}>
                    Campos: {perfil.campos.map((c) => c.nombre).join(', ')}
                  </p>
                )}
              </div>
            </div>

            <h3 className="campo-item-title" style={{ marginTop: 24 }}>Hoja de vida</h3>
            {editando ? (
              <div className="campo-form">
                <textarea
                  className="campo-textarea"
                  style={{ minHeight: 140 }}
                  placeholder="Formación, líneas de investigación, intereses…"
                  value={bio}
                  onChange={(e) => setBio(e.target.value)}
                />
                <div className="campo-row" style={{ marginBottom: 0 }}>
                  <button type="button" className="campo-btn campo-btn-ghost" onClick={() => { setEditando(false); setBio(perfil.bio || '') }}>
                    Cancelar
                  </button>
                  <button type="button" className="campo-btn" onClick={guardarBio} disabled={guardando}>
                    {guardando ? 'Guardando…' : 'Guardar'}
                  </button>
                </div>
              </div>
            ) : (
              <>
                <p className="paper-resumen">
                  {perfil.bio || 'Sin biografía todavía.'}
                </p>
                {perfil.es_mio && (
                  <button type="button" className="campo-btn campo-btn-ghost" onClick={() => setEditando(true)}>
                    Editar hoja de vida
                  </button>
                )}
              </>
            )}

            <h3 className="campo-item-title" style={{ marginTop: 24 }}>Currículum (CV)</h3>
            <div className="campo-item-meta">
              {perfil.cv_archivo ? (
                <a href={mediaUrl(perfil.cv_archivo)} target="_blank" rel="noreferrer" className="campo-back">
                  Ver / descargar CV
                </a>
              ) : (
                <span className="campo-muted">Sin CV subido.</span>
              )}
              {perfil.es_mio && (
                <label className="campo-back" style={{ cursor: 'pointer' }}>
                  {perfil.cv_archivo ? 'Reemplazar CV' : 'Subir CV'}
                  <input type="file" hidden onChange={subirCV} />
                </label>
              )}
            </div>
          </>
        )}
      </div>
    </div>
  )
}
