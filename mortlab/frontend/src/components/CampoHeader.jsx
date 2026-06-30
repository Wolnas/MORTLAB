import { useEffect, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { getCurrentUser } from '../api/auth'
import Campana from './Campana'

// Header reutilizable para el dashboard del campo y sus pantallas de detalle.
// `nombreCampo` se pasa desde la pantalla; el usuario se carga vía /auth/me.
export default function CampoHeader({ nombreCampo, backTo }) {
  const navigate = useNavigate()
  const [usuario, setUsuario] = useState('')
  const [idUsuario, setIdUsuario] = useState(null)

  useEffect(() => {
    let active = true
    getCurrentUser()
      .then((u) => {
        if (!active) return
        setUsuario(`${u.nombre} ${u.apellido}`.trim())
        setIdUsuario(u.id_investigador)
      })
      .catch(() => {})
    return () => {
      active = false
    }
  }, [])

  return (
    <header className="campo-header">
      <div className="campo-header-left">
        {backTo && (
          <button
            type="button"
            className="campo-back"
            onClick={() => navigate(backTo)}
          >
            ← Volver
          </button>
        )}
        <h1 className="campo-header-title">{nombreCampo || 'Campo científico'}</h1>
      </div>
      <div className="campo-header-right">
        <Campana />
        <button
          type="button"
          className="campo-header-user campo-header-user--link"
          onClick={() => idUsuario && navigate(`/perfil/${idUsuario}`)}
        >
          {usuario}
        </button>
      </div>
    </header>
  )
}
