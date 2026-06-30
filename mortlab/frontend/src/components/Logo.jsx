import logo from '../assets/logo.png'

// Logo de MORTLAB: ícono de microscopio del laboratorio.
export default function Logo({ size = 84 }) {
  return (
    <div
      className="mortlab-logo"
      style={{ width: size, height: size }}
      aria-label="MORTLAB"
      role="img"
    >
      <img src={logo} alt="MORTLAB" width={size} height={size} />
    </div>
  )
}
