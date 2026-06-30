import { mediaUrl } from '../api/client'

// Tarjeta de evento con foto opcional. Reutilizada en el campo y en la vista global.
export default function EventoCard({ evento }) {
  return (
    <article className="campo-item evento-card">
      {evento.foto && (
        <img className="evento-foto" src={mediaUrl(evento.foto)} alt={evento.nombre} />
      )}
      <div className="evento-card-body">
        <h3 className="campo-item-title">{evento.nombre}</h3>
        <div className="campo-item-meta">
          <span className="campo-badge">{evento.tipo}</span>
          {evento.lugar && <span>{evento.lugar}</span>}
          {evento.fecha_inicio && <span>{evento.fecha_inicio}</span>}
          {evento.fecha_fin && <span>→ {evento.fecha_fin}</span>}
        </div>
        {evento.descripcion && (
          <p className="campo-muted" style={{ margin: '8px 0 0' }}>
            {evento.descripcion}
          </p>
        )}
        {evento.url && (
          <a href={evento.url} target="_blank" rel="noreferrer" className="campo-back">
            Más información
          </a>
        )}
      </div>
    </article>
  )
}
