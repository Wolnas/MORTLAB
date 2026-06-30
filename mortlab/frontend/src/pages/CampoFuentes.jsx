import { useEffect, useState } from 'react'
import { Navigate, useParams } from 'react-router-dom'
import { getToken } from '../api/auth'
import { mediaUrl } from '../api/client'
import { crearFuente, getFuentes } from '../api/campo'
import { subirArchivo } from '../api/uploads'
import CampoHeader from '../components/CampoHeader'
import './Campo.css'

const TIPOS = ['libro', 'articulo', 'sitio_web', 'tesis', 'revista', 'otro']

const FORM_VACIO = {
  titulo: '',
  tipo: 'libro',
  autores: '',
  editorial: '',
  anio: '',
  isbn: '',
  url: '',
  descripcion: '',
}

export default function CampoFuentes() {
  const { id_rama } = useParams()
  const [fuentes, setFuentes] = useState(null)
  const [busqueda, setBusqueda] = useState('')
  const [tipoFiltro, setTipoFiltro] = useState('')
  const [showForm, setShowForm] = useState(false)
  const [form, setForm] = useState(FORM_VACIO)
  const [file, setFile] = useState(null)
  const [saving, setSaving] = useState(false)
  const [error, setError] = useState('')

  function cargar(filtros) {
    getFuentes(id_rama, filtros)
      .then(setFuentes)
      .catch((err) =>
        setError(err?.response?.data?.detail || 'No se pudo cargar la bibliografía.'),
      )
  }

  useEffect(() => {
    cargar({})
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [id_rama])

  function buscar(e) {
    e.preventDefault()
    cargar({ busqueda, tipo: tipoFiltro })
  }

  function set(campo, valor) {
    setForm((f) => ({ ...f, [campo]: valor }))
  }

  async function handleCrear(e) {
    e.preventDefault()
    if (!form.titulo.trim()) return
    setSaving(true)
    setError('')
    try {
      let archivo = null
      if (file) {
        const subido = await subirArchivo(file)
        archivo = subido.url
      }
      await crearFuente(id_rama, {
        titulo: form.titulo,
        tipo: form.tipo,
        autores: form.autores || null,
        editorial: form.editorial || null,
        anio: form.anio ? Number(form.anio) : null,
        isbn: form.isbn || null,
        url: form.url || null,
        archivo,
        descripcion: form.descripcion || null,
      })
      setForm(FORM_VACIO)
      setFile(null)
      setShowForm(false)
      cargar({ busqueda, tipo: tipoFiltro })
    } catch (err) {
      setError(err?.response?.data?.detail || 'No se pudo guardar la fuente.')
    } finally {
      setSaving(false)
    }
  }

  if (!getToken()) return <Navigate to="/login" replace />

  return (
    <div className="campo-screen">
      <CampoHeader nombreCampo="Bibliografía" backTo={`/campo/${id_rama}`} />

      <div className="campo-body">
        <div className="campo-row">
          <div>
            <h2 className="campo-section-title">Bibliografía centralizada</h2>
            <p className="campo-section-sub">Libros, tesis, revistas e informes del campo.</p>
          </div>
          {!showForm && (
            <button type="button" className="campo-btn" onClick={() => setShowForm(true)}>
              Agregar fuente
            </button>
          )}
        </div>

        <form className="papers-filtros" onSubmit={buscar}>
          <input
            className="campo-input"
            placeholder="Buscar por título, autores o editorial…"
            value={busqueda}
            onChange={(e) => setBusqueda(e.target.value)}
          />
          <select className="campo-select" value={tipoFiltro} onChange={(e) => setTipoFiltro(e.target.value)}>
            <option value="">Todos los tipos</option>
            {TIPOS.map((t) => (
              <option key={t} value={t}>{t}</option>
            ))}
          </select>
          <button type="submit" className="campo-btn">Buscar</button>
        </form>

        {error && <p className="campo-error">{error}</p>}

        {showForm && (
          <form className="campo-form" onSubmit={handleCrear}>
            <input className="campo-input" placeholder="Título *" value={form.titulo}
              onChange={(e) => set('titulo', e.target.value)} maxLength={300} required />
            <select className="campo-select" value={form.tipo} onChange={(e) => set('tipo', e.target.value)}>
              {TIPOS.map((t) => (
                <option key={t} value={t}>{t}</option>
              ))}
            </select>
            <input className="campo-input" placeholder="Autores" value={form.autores}
              onChange={(e) => set('autores', e.target.value)} />
            <div className="papers-filtros" style={{ margin: 0 }}>
              <input className="campo-input" placeholder="Editorial" value={form.editorial}
                onChange={(e) => set('editorial', e.target.value)} maxLength={200} />
              <input className="campo-input" placeholder="Año" type="number" value={form.anio}
                onChange={(e) => set('anio', e.target.value)} style={{ maxWidth: 110 }} />
              <input className="campo-input" placeholder="ISBN" value={form.isbn}
                onChange={(e) => set('isbn', e.target.value)} maxLength={20} />
            </div>
            <input className="campo-input" placeholder="Enlace (URL)" value={form.url}
              onChange={(e) => set('url', e.target.value)} />
            <label className="papers-filtro-fecha">
              Archivo (PDF, etc. · máx. 25 MB)
              <input type="file" className="campo-input" onChange={(e) => setFile(e.target.files?.[0] || null)} />
            </label>
            <textarea className="campo-textarea" placeholder="Descripción" value={form.descripcion}
              onChange={(e) => set('descripcion', e.target.value)} />
            <div className="campo-row" style={{ marginBottom: 0 }}>
              <button type="button" className="campo-btn campo-btn-ghost" onClick={() => setShowForm(false)}>
                Cancelar
              </button>
              <button type="submit" className="campo-btn" disabled={saving}>
                {saving ? 'Guardando…' : 'Guardar fuente'}
              </button>
            </div>
          </form>
        )}

        {fuentes && fuentes.length === 0 && (
          <p className="campo-muted">No se encontraron fuentes.</p>
        )}

        <div className="campo-list">
          {(fuentes || []).map((f) => (
            <article key={f.id_fuente} className="campo-item">
              <div className="papers-item-head">
                <h3 className="campo-item-title">{f.titulo}</h3>
                <span className="campo-badge">{f.tipo}</span>
              </div>
              <div className="campo-item-meta">
                {f.autores && <span>{f.autores}</span>}
                {f.editorial && <span>{f.editorial}</span>}
                {f.anio && <span>{f.anio}</span>}
                {f.isbn && <span>ISBN: {f.isbn}</span>}
              </div>
              {f.descripcion && (
                <p className="campo-muted" style={{ margin: '6px 0' }}>{f.descripcion}</p>
              )}
              <div className="campo-item-meta">
                {f.archivo && (
                  <a href={mediaUrl(f.archivo)} target="_blank" rel="noreferrer" className="campo-back">
                    Descargar
                  </a>
                )}
                {f.url && (
                  <a href={f.url} target="_blank" rel="noreferrer" className="campo-back">
                    Abrir enlace
                  </a>
                )}
              </div>
            </article>
          ))}
        </div>
      </div>
    </div>
  )
}
