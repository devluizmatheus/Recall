import { useEffect, useRef, useState } from 'react'
import { HexColorInput, HexColorPicker } from 'react-colorful'
import { api, routes } from '../api'
import { useTags } from '../hooks'
import {
  ErrorMessage,
  TagBadge,
  buttonClass,
  inputClass,
  secondaryButtonClass,
} from '../components/ui'

const palette = ['#6B7280', '#EF4444', '#F59E0B', '#22C55E', '#3B82F6', '#8B5CF6', '#EC4899']

function ColorPicker({ value, onChange }) {
  const [open, setOpen] = useState(false)
  const ref = useRef(null)
  const isCustom = !palette.includes(value.toUpperCase())

  // Fecha o popup ao clicar fora dele
  useEffect(() => {
    if (!open) return
    function handleClick(event) {
      if (ref.current && !ref.current.contains(event.target)) setOpen(false)
    }
    document.addEventListener('mousedown', handleClick)
    return () => document.removeEventListener('mousedown', handleClick)
  }, [open])

  return (
    <div className="flex items-center gap-2">
      {palette.map((color) => (
        <button
          key={color}
          type="button"
          onClick={() => onChange(color)}
          className={`h-6 w-6 rounded-full ${
            value.toUpperCase() === color ? 'ring-2 ring-ink ring-offset-2 ring-offset-card' : ''
          }`}
          style={{ backgroundColor: color }}
        />
      ))}

      <div ref={ref} className="relative">
        <button
          type="button"
          title="Escolher outra cor"
          onClick={() => setOpen(!open)}
          className={`relative block h-6 w-6 rounded-full ${
            isCustom ? 'ring-2 ring-ink ring-offset-2 ring-offset-card' : ''
          }`}
          style={{
            background: 'conic-gradient(red, magenta, blue, cyan, lime, yellow, red)',
          }}
        >
          {isCustom && (
            <span
              className="absolute inset-1.5 rounded-full border-2 border-card"
              style={{ backgroundColor: value }}
            />
          )}
        </button>

        {open && (
          <div className="absolute left-0 top-9 z-10 w-56 rounded-xl border border-rule bg-card p-3 shadow-lg">
            <HexColorPicker color={value} onChange={onChange} style={{ width: '100%' }} />

            <div className="mt-3 flex items-center gap-2">
              <span
                className="h-8 w-8 shrink-0 rounded-lg border border-rule"
                style={{ backgroundColor: value }}
              />
              <div className="flex flex-1 items-center rounded-lg border border-rule px-2 focus-within:border-pen">
                <span className="text-sm text-graphite">#</span>
                <HexColorInput
                  color={value}
                  onChange={onChange}
                  className="w-full px-1 py-1.5 text-sm uppercase outline-none"
                />
              </div>
            </div>
          </div>
        )}
      </div>
    </div>
  )
}

export default function Tags() {
  const { tags, reload } = useTags()
  const [name, setName] = useState('')
  const [color, setColor] = useState(palette[4])
  const [editing, setEditing] = useState(null)
  const [error, setError] = useState('')

  async function run(action) {
    setError('')
    try {
      await action()
      await reload()
    } catch (err) {
      setError(err.message)
    }
  }

  function create(event) {
    event.preventDefault()
    run(async () => {
      await api(`${routes.tags}/`, { method: 'POST', body: { name, color } })
      setName('')
    })
  }

  function save() {
    run(async () => {
      await api(`${routes.tags}/${editing.id}`, {
        method: 'PUT',
        body: { name: editing.name, color: editing.color },
      })
      setEditing(null)
    })
  }

  function remove(tag) {
    if (!window.confirm(`Apagar a etiqueta "${tag.name}"?`)) return
    run(() => api(`${routes.tags}/${tag.id}`, { method: 'DELETE' }))
  }

  return (
    <div className="max-w-2xl">
      <h2 className="mb-6 text-2xl font-bold">Etiquetas</h2>

      <form onSubmit={create} className="mb-6 flex flex-col gap-3 rounded-xl border border-rule bg-card p-4">
        <input
          className={inputClass}
          placeholder="Nome da etiqueta"
          value={name}
          onChange={(e) => setName(e.target.value)}
          required
        />
        <ColorPicker value={color} onChange={setColor} />
        <button type="submit" className={`${buttonClass} self-start`}>
          Criar etiqueta
        </button>
      </form>

      <ErrorMessage>{error}</ErrorMessage>

      <ul className="mt-3 flex flex-col gap-2">
        {tags.map((tag) =>
          editing?.id === tag.id ? (
            <li key={tag.id} className="flex flex-col gap-3 rounded-xl border border-rule bg-card p-4">
              <input
                className={inputClass}
                value={editing.name}
                onChange={(e) => setEditing({ ...editing, name: e.target.value })}
              />
              <ColorPicker
                value={editing.color}
                onChange={(value) => setEditing({ ...editing, color: value })}
              />
              <div className="flex gap-2">
                <button onClick={save} className={buttonClass}>Salvar</button>
                <button onClick={() => setEditing(null)} className={secondaryButtonClass}>Cancelar</button>
              </div>
            </li>
          ) : (
            <li key={tag.id} className="flex items-center justify-between rounded-xl border border-rule bg-card px-4 py-3">
              <TagBadge tag={tag} />
              <div className="flex gap-3 text-sm">
                <button onClick={() => setEditing({ ...tag })} className="text-graphite hover:text-pen">
                  Editar
                </button>
                <button onClick={() => remove(tag)} className="text-graphite hover:text-red-600 dark:hover:text-red-400">
                  Apagar
                </button>
              </div>
            </li>
          ),
        )}
        {tags.length === 0 && (
          <p className="text-center text-graphite">Nenhuma etiqueta ainda.</p>
        )}
      </ul>
    </div>
  )
}
