import { useEffect, useState } from 'react'
import { Navigate, useNavigate } from 'react-router-dom'
import { getToken, logout } from '../api/auth'
import { getMisCampos } from '../api/campos'
import FieldSelectionModal from '../components/FieldSelectionModal'
import CampoBubbles from '../components/CampoBubbles'
import Campana from '../components/Campana'
import './Home.css'

export default function Home() {
  const token = getToken()
  const navigate = useNavigate()
  const [checking, setChecking] = useState(true)
  const [campos, setCampos] = useState([])
  const [needsField, setNeedsField] = useState(false)
  const [showSelector, setShowSelector] = useState(false)

  function cargarCampos() {
    getMisCampos()
      .then((data) => {
        setCampos(data.campos || [])
        setNeedsField(!data.has_campos)
        setChecking(false)
      })
      .catch(() => setChecking(false))
  }

  useEffect(() => {
    if (!token) return
    cargarCampos()
  }, [token])

  if (!token) return <Navigate to="/login" replace />

  function handleLogout() {
    logout()
    navigate('/login', { replace: true })
  }

  return (
    <div className="home-screen">
      {!checking && (
        <div className="home-panel">
          <div className="home-topbar">
            <Campana />
          </div>
          <h1 className="home-title">MORTLAB</h1>
          <p className="home-text">Selecciona un campo para entrar a su panel.</p>

          <CampoBubbles campos={campos} />

          <button
            type="button"
            className="home-campo-btn home-explorar"
            onClick={() => navigate('/global')}
          >
            Explorar papers y eventos de todos los campos
          </button>

          {campos.length < 2 && (
            <button
              type="button"
              className="home-campo-btn home-add-campo"
              onClick={() => setShowSelector(true)}
            >
              + Añadir campo
            </button>
          )}

          <button className="home-logout" type="button" onClick={handleLogout}>
            Cerrar sesión
          </button>
        </div>
      )}

      {/* Selección obligatoria la primera vez (sin campos). */}
      {needsField && <FieldSelectionModal onDone={cargarCampos} />}

      {/* Añadir el segundo campo: excluye los ya asignados y permite cancelar. */}
      {showSelector && !needsField && (
        <FieldSelectionModal
          excludeIds={campos.map((c) => c.id_rama)}
          onClose={() => setShowSelector(false)}
          onDone={() => {
            setShowSelector(false)
            cargarCampos()
          }}
        />
      )}
    </div>
  )
}
