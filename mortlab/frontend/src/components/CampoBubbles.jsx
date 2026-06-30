import { useNavigate } from 'react-router-dom'
import { BUBBLES, ORDER } from './fieldConfig'
import './FieldSelectionModal.css'

// Burbujas animadas para ENTRAR al panel de un campo desde Home.
// Reutiliza el estilo/animación del selector; al hacer click navega al dashboard.
export default function CampoBubbles({ campos }) {
  const navigate = useNavigate()

  const conocidos = campos
    .filter((c) => BUBBLES[c.nombre])
    .sort((a, b) => ORDER.indexOf(a.nombre) - ORDER.indexOf(b.nombre))

  return (
    <div className="field-bubbles">
      {conocidos.map((c) => {
        const { Icon, modifier } = BUBBLES[c.nombre]
        return (
          <button
            key={c.id_rama}
            type="button"
            className={`field-bubble field-bubble--${modifier}`}
            onClick={() => navigate(`/campo/${c.id_rama}`)}
          >
            <Icon />
            <span className="field-bubble-label">{c.nombre}</span>
          </button>
        )
      })}
    </div>
  )
}
