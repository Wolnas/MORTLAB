import { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { GoogleLogin } from '@react-oauth/google'
import Logo from '../components/Logo'
import { login, loginWithGoogle } from '../api/auth'
import './Auth.css'

export default function Login() {
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const navigate = useNavigate()

  async function handleSubmit(e) {
    e.preventDefault()
    setError('')
    setLoading(true)
    try {
      await login(email, password)
      navigate('/')
    } catch (err) {
      const detail = err?.response?.data?.detail
      setError(detail || 'No se pudo iniciar sesión. Inténtalo de nuevo.')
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
      setError(detail || 'No se pudo iniciar sesión con Google.')
    } finally {
      setLoading(false)
    }
  }

  function handleGoogleError() {
    setError('No se pudo iniciar sesión con Google. Inténtalo de nuevo.')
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
        <p className="auth-subtitle">Gestión de investigación científica</p>

        <form className="auth-form" onSubmit={handleSubmit}>
          <div className="auth-field">
            <label htmlFor="email">Correo electrónico</label>
            <input
              id="email"
              type="email"
              autoComplete="email"
              placeholder="tu@correo.com"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              required
            />
          </div>

          <div className="auth-field">
            <label htmlFor="password">Contraseña</label>
            <input
              id="password"
              type="password"
              autoComplete="current-password"
              placeholder="••••••••"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              required
            />
          </div>

          {error && <p className="auth-error">{error}</p>}

          <button className="auth-button" type="submit" disabled={loading}>
            {loading ? 'Ingresando…' : 'Iniciar sesión'}
          </button>
        </form>

        <div className="auth-divider">
          <span>o</span>
        </div>

        <div className="auth-google">
          <GoogleLogin
            onSuccess={handleGoogleSuccess}
            onError={handleGoogleError}
            text="continue_with"
            shape="rectangular"
            locale="es"
            width="356"
          />
        </div>

        <p className="auth-alt">
          ¿No tienes cuenta?{' '}
          <Link className="auth-link" to="/register">
            Regístrate
          </Link>
        </p>
      </div>
    </div>
  )
}
