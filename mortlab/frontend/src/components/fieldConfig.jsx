// Configuración compartida de los campos científicos: íconos animados y orden.
// Usado tanto por el selector (FieldSelectionModal) como por la entrada al
// panel desde Home, para no duplicar los SVG ni el mapeo por nombre de rama.

export function LeafIcon({ size = 40 }) {
  return (
    <svg
      width={size}
      height={size}
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth="1.7"
      strokeLinecap="round"
      strokeLinejoin="round"
    >
      <path d="M11 20A7 7 0 0 1 9.8 6.1C15.5 5 17 4.48 19 2c1 2 2 4.18 2 8 0 5.5-4.78 10-10 10Z" />
      <path d="M2 21c0-3 1.85-5.36 5.08-6" />
    </svg>
  )
}

export function ChipIcon({ size = 40 }) {
  return (
    <svg
      width={size}
      height={size}
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth="1.7"
      strokeLinecap="round"
      strokeLinejoin="round"
    >
      <rect x="6" y="6" width="12" height="12" rx="2" />
      <path d="M9 2v2M15 2v2M9 20v2M15 20v2M2 9h2M2 15h2M20 9h2M20 15h2" />
      <rect x="9.5" y="9.5" width="5" height="5" rx="1" />
    </svg>
  )
}

// Mapeo por nombre EXACTO de la rama raíz en la base de datos.
export const BUBBLES = {
  'Biología': { Icon: LeafIcon, modifier: 'bio' },
  'Informática': { Icon: ChipIcon, modifier: 'info' },
}

export const ORDER = ['Biología', 'Informática']
