import { mediaUrl } from '../api'

// Peças pequenas reaproveitadas em várias telas

export function Modal({ title, onClose, children }) {
  return (
    <div
      className="fixed inset-0 z-50 flex items-center justify-center bg-ink/30 dark:bg-black/60 p-4"
      onClick={onClose}
    >
      <div
        className="w-full max-w-lg rounded-2xl bg-card p-6 shadow-2xl"
        onClick={(event) => event.stopPropagation()}
      >
        <div className="mb-5 flex items-center justify-between">
          <h2 className="text-lg font-bold">{title}</h2>
          <button
            onClick={onClose}
            aria-label="Fechar"
            className="flex h-8 w-8 items-center justify-center rounded-full text-graphite hover:bg-paper hover:text-ink"
          >
            ✕
          </button>
        </div>
        {children}
      </div>
    </div>
  )
}

export function TagBadge({ tag }) {
  if (!tag) return null
  return (
    <span
      className="inline-flex items-center gap-1.5 rounded-full px-2.5 py-0.5 text-xs font-medium"
      style={{ backgroundColor: `${tag.color}1F`, color: tag.color }}
    >
      <span className="h-2 w-2 rounded-full" style={{ backgroundColor: tag.color }} />
      {tag.name}
    </span>
  )
}

export function ErrorMessage({ children }) {
  if (!children) return null
  return (
    <p className="rounded-lg bg-red-50 dark:bg-red-950/40 px-3 py-2 text-sm text-red-700 dark:text-red-300">{children}</p>
  )
}

export const inputClass =
  'w-full rounded-lg border border-rule bg-card px-3 py-2 text-sm outline-none placeholder:text-graphite/60 focus:border-pen focus:ring-2 focus:ring-pen/15'

export const buttonClass =
  'rounded-lg bg-pen px-4 py-2 text-sm font-semibold text-white hover:bg-pen-dark focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-pen disabled:opacity-50'

export const secondaryButtonClass =
  'rounded-lg border border-rule bg-card px-4 py-2 text-sm font-medium text-ink hover:bg-paper focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-pen'

// Foto de perfil: mostra a imagem, ou a inicial do nome se não tiver foto
export function Avatar({ user, className = 'h-9 w-9 text-sm' }) {
  const src = mediaUrl(user?.icon)
  if (src) {
    return <img src={src} alt="" className={`shrink-0 rounded-full object-cover ${className}`} />
  }
  return (
    <div className={`flex shrink-0 items-center justify-center rounded-full bg-pen font-bold text-white ${className}`}>
      {user?.name?.charAt(0).toUpperCase()}
    </div>
  )
}
