import { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { GoogleLogin } from '@react-oauth/google'
import Logo from '../components/Logo'
import { register, loginWithGoogle } from '../api/auth'
import './Auth.css'

const EMPTY = {
  nombre: '',
  apellido: '',
  email: '',
  institucion: '',
  rol: 'estudiante',
  password: '',
  confirm: '',
}

// Roles disponibles. tutor/PI pueden aprobar papers y crear eventos.
const ROLES = [
  { value: 'estudiante', label: 'Estudiante' },
  { value: 'investigador', label: 'Investigador' },
  { value: 'tutor', label: 'Tutor' },
  { value: 'PI', label: 'PI (investigador principal)' },
]

export default function Register() {
  const [form, setForm] = useState(EMPTY)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const navigate = useNavigate()

  function update(field) {
    return (e) => setForm((f) => ({ ...f, [field]: e.target.value }))
  }

  async function handleSubmit(e) {
    e.preventDefault()
    setError('')

    if (form.password !== form.confirm) {
      setError('Las contraseñas no coinciden.')
      return
    }
    if (form.password.length < 8) {
      setError('La contraseña debe tener al menos 8 caracteres.')
      return
    }

    setLoading(true)
    try {
      await register({
        nombre: form.nombre,
        apellido: form.apellido,
        email: form.email,
        institucion: form.institucion || null,
        rol: form.rol,
        password: form.password,
      })
      navigate('/')
    } catch (err) {
      const detail = err?.response?.data?.detail
      setError(detail || 'No se pudo crear la cuenta. Inténtalo de nuevo.')
    } finally {
      setLoading(false)
    }
  }

  async function handleGoogleSuccess(credentialResponse) {
    setError('')
    setLoading(true)
    try {
      await loginWithGoogle(credentialResponse.credential)
      navigate('/')
    } catch (err) {
      const detail = err?.response?.data?.detail
      setError(detail || 'No se pudo registrar con Google.')
    } finally {
      setLoading(false)
    }
  }

  function handleGoogleError() {
    setError('No se pudo registrar con Google. Inténtalo de nuevo.')
  }

  return (
    <div className="auth-screen">
      <div className="auth-bg" aria-hidden="true">
        <span className="auth-bg-circle auth-bg-circle--one" />
        <span className="auth-bg-circle auth-bg-circle--two" />
      </div>

      <div className="auth-card">
        <Logo />
        <h1 className="auth-title">MORTLAB</h1>
        <p className="auth-subtitle">Crea tu cuenta de investigador</p>

        <form className="auth-form" onSubmit={handleSubmit}>
          <div className="auth-row">
            <div className="auth-field">
              <label htmlFor="nombre">Nombre</label>
              <input
                id="nombre"
                type="text"
                autoComplete="given-name"
                placeholder="Ada"
                value={form.nombre}
                onChange={update('nombre')}
                required
              />
            </div>
            <div className="auth-field">
              <label htmlFor="apellido">Apellido</label>
              <input
                id="apellido"
                type="text"
                autoComplete="family-name"
                placeholder="Lovelace"
                value={form.apellido}
                onChange={update('apellido')}
                required
              />
            </div>
          </div>

          <div className="auth-field">
            <label htmlFor="email">Correo electrónico</label>
            <input
              id="email"
              type="email"
              autoComplete="email"
              placeholder="tu@correo.com"
              value={form.email}
              onChange={update('email')}
              required
            />
          </div>

          <div className="auth-field">
            <label htmlFor="institucion">Institución</label>
            <input
              id="institucion"
              type="text"
              autoComplete="organization"
              placeholder="Universidad / Laboratorio"
              value={form.institucion}
              onChange={update('institucion')}
            />
          </div>

          <div className="auth-field">
            <label htmlFor="rol">Rol</label>
            <select id="rol" value={form.rol} onChange={update('rol')}>
              {ROLES.map((r) => (
                <option key={r.value} value={r.value}>
                  {r.label}
                </option>
              ))}
            </select>
          </div>

          <div className="auth-row">
            <div className="auth-field">
              <label htmlFor="password">Contraseña</label>
              <input
                id="password"
                type="password"
                autoComplete="new-password"
                placeholder="••••••••"
                value={form.password}
                onChange={update('password')}
                required
              />
            </div>
            <div className="auth-field">
              <label htmlFor="confirm">Confirmar contraseña</label>
              <input
                id="confirm"
                type="password"
                autoComplete="new-password"
                placeholder="••••••••"
                value={form.confirm}
                onChange={update('confirm')}
                required
              />
            </div>
          </div>

          {error && <p className="auth-error">{error}</p>}

          <button className="auth-button" type="submit" disabled={loading}>
            {loading ? 'Creando cuenta…' : 'Crear cuenta'}
          </button>
        </form>

        <div className="auth-divider">
          <span>o</span>
        </div>

        <div className="auth-google">
          <GoogleLogin
            onSuccess={handleGoogleSuccess}
            onError={handleGoogleError}
            text="signup_with"
            shape="rectangular"
            locale="es"
            width="356"
          />
        </div>

        <p className="auth-alt">
          ¿Ya tienes cuenta?{' '}
          <Link className="auth-link" to="/login">
            Inicia sesión
          </Link>
        </p>
      </div>
    </div>
  )
}
