import { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { api, routes } from '../api'
import { useAuth } from '../auth'
import ThemeToggle from '../components/ThemeToggle'
import { ErrorMessage } from '../components/ui'

// Campos e botão maiores, só nas telas de entrada
const authInput =
  'w-full rounded-xl border border-rule bg-card px-4 py-3 text-base outline-none placeholder:text-graphite/60 focus:border-pen focus:ring-2 focus:ring-pen/15'
const authButton =
  'rounded-xl bg-pen px-4 py-3 text-base font-semibold text-white hover:bg-pen-dark focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-pen disabled:opacity-50'

export default function Register() {
  const { login } = useAuth()
  const navigate = useNavigate()
  const [form, setForm] = useState({
    name: '',
    email: '',
    password: '',
    password_confirm: '',
  })
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)

  function update(field) {
    return (event) => setForm({ ...form, [field]: event.target.value })
  }

  async function handleSubmit(event) {
    event.preventDefault()
    setLoading(true)
    setError('')
    try {
      await api(`${routes.users}/`, { method: 'POST', body: form })
      await login(form.email, form.password)
      navigate('/')
    } catch (err) {
      setError(err.message)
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
        <p className="mb-3 text-lg text-graphite">Crie sua conta</p>

        <input className={authInput} placeholder="Nome" value={form.name} onChange={update('name')} required />
        <input type="email" className={authInput} placeholder="E-mail" value={form.email} onChange={update('email')} required />
        <input type="password" className={authInput} placeholder="Senha" value={form.password} onChange={update('password')} required />
        <input type="password" className={authInput} placeholder="Confirme a senha" value={form.password_confirm} onChange={update('password_confirm')} required />

        <p className="text-sm text-graphite">
          Mínimo de 8 caracteres, com uma letra maiúscula, um número e um caractere especial (!@#$%&*).
        </p>

        <ErrorMessage>{error}</ErrorMessage>

        <button type="submit" disabled={loading} className={`mt-1 ${authButton}`}>
          {loading ? 'Criando...' : 'Criar conta'}
        </button>

        <p className="mt-1 text-center text-graphite">
          Já tem conta?{' '}
          <Link to="/login" className="font-medium text-pen hover:underline">
            Entrar
          </Link>
        </p>
      </form>
    </div>
  )
}