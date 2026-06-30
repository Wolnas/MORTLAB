import { useEffect, useState } from 'react'
import { getRamasRaices, seleccionarCampo } from '../api/campos'
import { BUBBLES, ORDER } from './fieldConfig'
import './FieldSelectionModal.css'

export default function FieldSelectionModal({ onDone, onClose, excludeIds = [] }) {
  const [ramas, setRamas] = useState([])
  const [selected, setSelected] = useState(null)
  const [saving, setSaving] = useState(false)
  const [error, setError] = useState('')

  useEffect(() => {
    let active = true
    getRamasRaices()
      .then((data) => {
        if (!active) return
        // Solo ramas conocidas (Biología, Informática), sin las ya asignadas.
        const known = data
          .filter((r) => BUBBLES[r.nombre])
          .filter((r) => !excludeIds.includes(r.id_rama))
        known.sort((a, b) => ORDER.indexOf(a.nombre) - ORDER.indexOf(b.nombre))
        setRamas(known)
      })
      .catch(() => active && setError('No se pudieron cargar los campos.'))
    return () => {
      active = false
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [])

  async function handleContinue() {
    if (selected == null) return
    setError('')
    setSaving(true)
    try {
      await seleccionarCampo(selected)
      if (onDone) onDone()
    } catch (err) {
      const detail = err?.response?.data?.detail
      setError(detail || 'No se pudo guardar tu campo. Inténtalo de nuevo.')
    } finally {
      setSaving(false)
    }
  }

  return (
    <div className="field-overlay" role="dialog" aria-modal="true">
      <div className="field-modal">
        <h2 className="field-title">Elige tu campo científico</h2>
        <p className="field-subtitle">
          Podrás explorar sus sub-áreas dentro de la app.
        </p>

        <div className="field-bubbles">
          {ramas.map((rama) => {
            const { Icon, modifier } = BUBBLES[rama.nombre]
            const isSelected = selected === rama.id_rama
            return (
              <button
                key={rama.id_rama}
                type="button"
                className={
                  `field-bubble field-bubble--${modifier}` +
                  (isSelected ? ' is-selected' : '')
                }
                aria-pressed={isSelected}
                onClick={() => setSelected(rama.id_rama)}
              >
                <Icon />
                <span className="field-bubble-label">{rama.nombre}</span>
              </button>
            )
          })}
        </div>

        <button
          type="button"
          className="field-continue"
          disabled={selected == null || saving}
          onClick={handleContinue}
        >
          {saving ? 'Guardando…' : 'Continuar'}
        </button>

        {onClose && (
          <button type="button" className="field-cancel" onClick={onClose}>
            Cancelar
          </button>
        )}

        {error && <p className="field-error">{error}</p>}
      </div>
    </div>
  )
}
