import { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { useAuth } from '../auth'
import ThemeToggle from '../components/ThemeToggle'
import { ErrorMessage } from '../components/ui'

// Campos e botão maiores, só nas telas de entrada
const authInput =
  'w-full rounded-xl border border-rule bg-card px-4 py-3 text-base outline-none placeholder:text-graphite/60 focus:border-pen focus:ring-2 focus:ring-pen/15'
const authButton =
  'rounded-xl bg-pen px-4 py-3 text-base font-semibold text-white hover:bg-pen-dark focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-pen disabled:opacity-50'

export default function Login() {
  const { login } = useAuth()
  const navigate = useNavigate()
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)

  async function handleSubmit(event) {
    event.preventDefault()
    setLoading(true)
    setError('')
    try {
      await login(email, password)
      navigate('/')
    } catch (err) {
      setError(err.status === 401 ? 'E-mail ou senha incorretos.' : err.message)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="flex min-h-screen items-center justify-center bg-paper p-4">
      <ThemeToggle />
      <form
        onSubmit={handleSubmit}
        className="flex w-full max-w-md flex-col gap-4 rounded-2xl border border-rule bg-card p-10 shadow-sm"
      >
        <h1 className="text-4xl font-extrabold tracking-tight">
          <span className="highlight">Recall</span>
        </h1>
        <p className="mb-3 text-lg text-graphite">Entre na sua conta</p>

        <input
          type="email"
          className={authInput}
          placeholder="E-mail"
          value={email}
          onChange={(e) => setEmail(e.target.value)}
          required
        />
        <input
          type="password"
          className={authInput}
          placeholder="Senha"
          value={password}
          onChange={(e) => setPassword(e.target.value)}
          required
        />

        <ErrorMessage>{error}</ErrorMessage>

        <button type="submit" disabled={loading} className={`mt-1 ${authButton}`}>
          {loading ? 'Entrando...' : 'Entrar'}
        </button>

        <p className="mt-1 text-center text-graphite">
          Não tem conta?{' '}
          <Link to="/cadastro" className="font-medium text-pen hover:underline">
            Cadastre-se
          </Link>
        </p>
      </form>
    </div>
  )
}