import { Navigate, useParams } from 'react-router-dom'
import { getToken } from '../api/auth'
import CampoHeader from '../components/CampoHeader'
import './Campo.css'

// Pantalla provisional para secciones cuyo listado aún no tiene endpoint
// (Papers, Bibliografía): el dashboard ya muestra sus conteos.
export default function CampoPlaceholder({ titulo, descripcion }) {
  const { id_rama } = useParams()
  if (!getToken()) return <Navigate to="/login" replace />

  return (
    <div className="campo-screen">
      <CampoHeader nombreCampo={titulo} backTo={`/campo/${id_rama}`} />
      <div className="campo-body">
        <h2 className="campo-section-title">{titulo}</h2>
        <p className="campo-section-sub">{descripcion}</p>
        <p className="campo-muted">El listado de esta sección estará disponible pronto.</p>
      </div>
    </div>
  )
}
