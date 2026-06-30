import { useEffect, useState } from 'react'
import { Navigate, useNavigate, useParams } from 'react-router-dom'
import { getToken } from '../api/auth'
import { getResumenCampo } from '../api/campo'
import CampoHeader from '../components/CampoHeader'
import './Campo.css'

// Definición de las 5 secciones del dashboard. `key` apunta al conteo del resumen.
const SECCIONES = [
  { key: 'total_papers', nombre: 'Papers', desc: 'Investigaciones formales', ruta: 'papers' },
  { key: 'total_eventos', nombre: 'Eventos', desc: 'Congresos y conferencias', ruta: 'eventos' },
  { key: 'mis_proyectos', nombre: 'Mis proyectos', desc: 'Tu ficha y equipo', ruta: 'proyectos' },
  { key: 'proyectos_foro', nombre: 'Foro de semilleros', desc: 'Proyectos de otros equipos', ruta: 'foro' },
  { key: 'total_fuentes', nombre: 'Bibliografía centralizada', desc: 'Libros, tesis y revistas', ruta: 'fuentes' },
]

export default function CampoDashboard() {
  const { id_rama } = useParams()
  const navigate = useNavigate()
  const [resumen, setResumen] = useState(null)
  const [error, setError] = useState('')

  useEffect(() => {
    let active = true
    getResumenCampo(id_rama)
      .then((data) => active && setResumen(data))
      .catch((err) => {
        if (!active) return
        setError(err?.response?.data?.detail || 'No se pudo cargar el campo.')
      })
    return () => {
      active = false
    }
  }, [id_rama])

  if (!getToken()) return <Navigate to="/login" replace />

  return (
    <div className="campo-screen">
      <CampoHeader nombreCampo={resumen?.nombre_campo} backTo="/" />

      <div className="campo-body">
        {error && <p className="campo-error">{error}</p>}

        {resumen && (
          <div className="campo-cards">
            {SECCIONES.map((s) => (
              <button
                key={s.ruta}
                type="button"
                className="campo-card"
                onClick={() => navigate(`/campo/${id_rama}/${s.ruta}`)}
              >
                <span className="campo-card-name">{s.nombre}</span>
                <span className="campo-card-desc">{s.desc}</span>
                <span className="campo-card-count">{resumen[s.key]}</span>
              </button>
            ))}
          </div>
        )}
      </div>
    </div>
  )
}
