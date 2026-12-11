import { useState } from 'react'
import { api, mediaUrl, routes } from '../api'
import { useAuth } from '../auth'
import {
  Avatar,
  ErrorMessage,
  buttonClass,
  inputClass,
} from '../components/ui'

// Botão que abre o seletor de arquivos do computador
function UploadButton({ label, onFile, className }) {
  return (
    <label className={`cursor-pointer ${className}`}>
      {label}
      <input
        type="file"
        accept="image/png,image/jpeg,image/webp"
        className="sr-only"
        onChange={(e) => {
          const file = e.target.files?.[0]
          if (file) onFile(file)
          e.target.value = '' // permite escolher o mesmo arquivo de novo
        }}
      />
    </label>
  )
}

const smallButton =
  'rounded-lg bg-card/90 px-3.5 py-2 text-sm font-semibold text-ink shadow-sm hover:bg-card'

// Botões um pouco maiores, só nesta página
const profileButton =
  'rounded-lg border border-rule bg-card px-5 py-2.5 text-base font-medium text-ink hover:bg-paper focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-pen'

export default function Profile() {
  const { user, setUser, logout } = useAuth()
  const [form, setForm] = useState(null) // { name, email } enquanto edita
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)

  async function run(action) {
    setError('')
    setBusy(true)
    try {
      await action()
    } catch (err) {
      setError(err.message)
    } finally {
      setBusy(false)
    }
  }

  // Envia a imagem pro back (field: 'icon' ou 'banner')
  function upload(field, file) {
    if (file.size > 2 * 1024 * 1024) {
      setError('A imagem pode ter no máximo 2 MB.')
      return
    }
    run(async () => {
      const formData = new FormData()
      formData.append('file', file)
      setUser(await api(`${routes.users}/me/${field}`, { method: 'POST', formData }))
    })
  }

  function removeImage(field) {
    run(async () => {
      setUser(await api(`${routes.users}/me/${field}`, { method: 'DELETE' }))
    })
  }

  function saveProfile(event) {
    event.preventDefault()
    const emailChanged = form.email.trim() !== user.email
    run(async () => {
      const updated = await api(`${routes.users}/me`, {
        method: 'PUT',
        body: { name: form.name.trim(), email: form.email.trim() },
      })
      setForm(null)
      if (emailChanged) {
        // O login usa o e-mail dentro do token, então é preciso entrar de novo
        window.alert('E-mail alterado. Entre de novo com o e-mail novo.')
        logout()
      } else {
        setUser(updated)
      }
    })
  }

  async function deleteAccount() {
    const ok = window.confirm(
      'Apagar sua conta? Todas as suas tarefas, notas e etiquetas serão apagadas junto. Isso não pode ser desfeito.',
    )
    if (!ok) return
    run(async () => {
      await api(`${routes.users}/me`, { method: 'DELETE' })
      logout()
    })
  }

  if (!user) return <p className="text-graphite">Carregando...</p>

  const bannerUrl = mediaUrl(user.banner)

  return (
    <div className="max-w-4xl">
      <h1 className="mb-8 text-3xl font-extrabold tracking-tight">Perfil</h1>

      <section className="overflow-hidden rounded-2xl border border-rule bg-card">
        {/* Capa */}
        <div
          className="relative h-60 bg-pen bg-cover bg-center"
          style={bannerUrl ? { backgroundImage: `url(${bannerUrl})` } : undefined}
        >
          <div className="absolute right-3 top-3 flex gap-2">
            <UploadButton
              label={bannerUrl ? 'Trocar capa' : 'Adicionar capa'}
              onFile={(file) => upload('banner', file)}
              className={smallButton}
            />
            {bannerUrl && (
              <button onClick={() => removeImage('banner')} className={smallButton}>
                Remover
              </button>
            )}
          </div>
        </div>

        <div className="px-8 pb-8">
          {/* Foto de perfil, sobre a capa */}
          <div className="relative z-10 -mt-16 flex items-end justify-between gap-4">
            <Avatar user={user} className="h-32 w-32 text-5xl ring-[6px] ring-card" />
            <div className="flex gap-2 pb-1">
              <UploadButton
                label={user.icon ? 'Trocar foto' : 'Adicionar foto'}
                onFile={(file) => upload('icon', file)}
                className={profileButton}
              />
              {user.icon && (
                <button onClick={() => removeImage('icon')} className={profileButton}>
                  Remover foto
                </button>
              )}
            </div>
          </div>

          {/* Nome e e-mail */}
          {form ? (
            <form onSubmit={saveProfile} className="mt-5 flex max-w-md flex-col gap-3">
              <label className="text-xs font-medium text-graphite">
                Nome
                <input
                  className={`${inputClass} mt-1`}
                  value={form.name}
                  onChange={(e) => setForm({ ...form, name: e.target.value })}
                  required
                />
              </label>
              <label className="text-xs font-medium text-graphite">
                E-mail
                <input
                  type="email"
                  className={`${inputClass} mt-1`}
                  value={form.email}
                  onChange={(e) => setForm({ ...form, email: e.target.value })}
                  required
                />
              </label>
              <div className="flex gap-2">
                <button type="submit" disabled={busy} className={buttonClass}>
                  Salvar
                </button>
                <button type="button" onClick={() => setForm(null)} className={profileButton}>
                  Cancelar
                </button>
              </div>
            </form>
          ) : (
            <div className="mt-4 flex flex-wrap items-end justify-between gap-3">
              <div className="min-w-0">
                <p className="truncate text-3xl font-extrabold tracking-tight">{user.name}</p>
                <p className="truncate text-lg text-graphite">{user.email}</p>
              </div>
              <button
                onClick={() => setForm({ name: user.name, email: user.email })}
                className={profileButton}
              >
                Editar perfil
              </button>
            </div>
          )}

          {busy && <p className="mt-3 text-sm text-graphite">Enviando...</p>}
          {error && (
            <div className="mt-4">
              <ErrorMessage>{error}</ErrorMessage>
            </div>
          )}

          <div className="mt-6 border-t border-rule pt-6">
            <button onClick={logout} className={profileButton}>
              Sair da conta
            </button>
          </div>
        </div>
      </section>

      <section className="mt-6 rounded-2xl border border-red-200 dark:border-red-900 bg-card p-8">
        <h2 className="text-lg font-bold text-red-700 dark:text-red-300">Apagar conta</h2>
        <p className="mt-1 text-graphite">
          Apaga sua conta e tudo o que está nela: tarefas, checklists, notas e etiquetas.
        </p>
        <button
          onClick={deleteAccount}
          className="mt-5 rounded-lg border border-red-300 dark:border-red-900 px-5 py-2.5 text-base font-semibold text-red-700 dark:text-red-300 hover:bg-red-50 dark:hover:bg-red-950/40 focus-visible:outline-2 focus-visible:outline-red-600"
        >
          Apagar minha conta
        </button>
      </section>
    </div>
  )
}
