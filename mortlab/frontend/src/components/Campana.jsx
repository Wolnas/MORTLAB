import { useEffect, useState } from 'react'
import { aceptarInvitacion, getInvitaciones, rechazarInvitacion } from '../api/proyecto'
import './Campana.css'

// Campana de invitaciones: muestra las pendientes y permite aceptar/rechazar.
export default function Campana() {
  const [invitaciones, setInvitaciones] = useState([])
  const [abierto, setAbierto] = useState(false)
  const [busy, setBusy] = useState(false)

  function cargar() {
    getInvitaciones()
      .then(setInvitaciones)
      .catch(() => {})
  }

  useEffect(() => {
    cargar()
    // Refresca cada 30 s para detectar invitaciones nuevas.
    const t = setInterval(cargar, 30000)
    return () => clearInterval(t)
  }, [])

  async function responder(accion, id) {
    setBusy(true)
    try {
      await (accion === 'aceptar' ? aceptarInvitacion(id) : rechazarInvitacion(id))
      cargar()
    } finally {
      setBusy(false)
    }
  }

  const total = invitaciones.length

  return (
    <div className="campana">
      <button
        type="button"
        className="campana-btn"
        onClick={() => setAbierto((v) => !v)}
        aria-label="Invitaciones"
      >
        <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor"
          strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round">
          <path d="M6 8a6 6 0 0 1 12 0c0 7 3 9 3 9H3s3-2 3-9" />
          <path d="M10.3 21a1.94 1.94 0 0 0 3.4 0" />
        </svg>
        {total > 0 && <span className="campana-badge">{total}</span>}
      </button>

      {abierto && (
        <div className="campana-panel">
          <p className="campana-titulo">Invitaciones</p>
          {total === 0 && <p className="campana-vacio">No tienes invitaciones.</p>}
          {invitaciones.map((inv) => (
            <div key={inv.id_invitacion} className="campana-item">
              <p className="campana-item-texto">
                <strong>{inv.invitador}</strong> te invitó a{' '}
                <strong>{inv.titulo_proyecto}</strong>
              </p>
              <div className="campana-acciones">
                <button
                  type="button"
                  className="campana-aceptar"
                  disabled={busy}
                  onClick={() => responder('aceptar', inv.id_invitacion)}
                >
                  Aceptar
                </button>
                <button
                  type="button"
                  className="campana-rechazar"
                  disabled={busy}
                  onClick={() => responder('rechazar', inv.id_invitacion)}
                >
                  Rechazar
                </button>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  )
}
