// Etiqueta de estado de un paper. No muestra nada si está 'publicado'
// (los publicados no necesitan distintivo en el listado).
const TEXTO = {
  pendiente: 'Pendiente de revisión',
  rechazado: 'Rechazado',
}

export default function EstadoPaper({ estado }) {
  if (estado === 'publicado' || !TEXTO[estado]) return null
  return <span className={`paper-estado paper-estado--${estado}`}>{TEXTO[estado]}</span>
}
