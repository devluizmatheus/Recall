import { useCallback, useEffect, useState } from 'react'
import ReactMarkdown from 'react-markdown'
import remarkGfm from 'remark-gfm'
import { api, routes } from '../api'
import { useTags } from '../hooks'
import { ErrorMessage, TagBadge, buttonClass } from '../components/ui'

const emptyDraft = { title: '', content: '', tag_id: '' }

// Troca [[Título]] por um link interno, no estilo do Obsidian
function linkify(content) {
  return content.replace(
    /\[\[([^\]\n]+)\]\]/g,
    (_, title) => `[${title}](#note-${encodeURIComponent(title)})`,
  )
}

function CloseIcon() {
  return (
    <svg viewBox="0 0 16 16" className="h-3 w-3" fill="none" stroke="currentColor" strokeWidth="2" aria-hidden="true">
      <path d="M4 4l8 8M12 4l-8 8" strokeLinecap="round" />
    </svg>
  )
}

export default function Notes() {
  const [notes, setNotes] = useState([])
  const [selectedId, setSelectedId] = useState(null) // id da nota, 'new' ou null
  const [draft, setDraft] = useState(emptyDraft)
  const [mode, setMode] = useState('preview') // 'edit' ou 'preview'
  const [search, setSearch] = useState('')
  const [error, setError] = useState('')
  const [saving, setSaving] = useState(false)
  const { tags } = useTags()

  const hasTitle = draft.title.trim().length > 0

  const load = useCallback(async () => {
    try {
      setNotes(await api(`${routes.notes}/?limit=500`))
    } catch (err) {
      setError(err.message)
    }
  }, [])

  useEffect(() => {
    load()
  }, [load])

  function openNote(note) {
    setSelectedId(note.id)
    setDraft({ title: note.title, content: note.content, tag_id: note.tag_id ?? '' })
    setMode('preview')
    setError('')
  }

  function newNote(title = '') {
    setSelectedId('new')
    setDraft({ ...emptyDraft, title })
    setMode('edit')
    setError('')
  }

  // Clique num link [[...]]: abre a nota com esse título, ou cria uma nova
  function openByTitle(title) {
    const note = notes.find((n) => n.title.toLowerCase() === title.toLowerCase())
    if (note) openNote(note)
    else newNote(title)
  }

  async function save() {
    if (!hasTitle) {
      setError('Dê um título à nota antes de salvar.')
      return
    }

    setSaving(true)
    setError('')
    const body = {
      title: draft.title.trim(),
      content: draft.content,
      tag_id: draft.tag_id ? Number(draft.tag_id) : null,
    }
    try {
      const saved =
        selectedId === 'new'
          ? await api(`${routes.notes}/`, { method: 'POST', body })
          : await api(`${routes.notes}/${selectedId}`, { method: 'PUT', body })
      await load()
      setSelectedId(saved.id)
      setMode('preview')
    } catch (err) {
      setError(err.message)
    } finally {
      setSaving(false)
    }
  }

  async function remove(note) {
    const name = note.title || 'Sem título'
    if (!window.confirm(`Apagar a nota "${name}"?`)) return
    try {
      await api(`${routes.notes}/${note.id}`, { method: 'DELETE' })
      if (selectedId === note.id) {
        setSelectedId(null)
        setDraft(emptyDraft)
      }
      await load()
    } catch (err) {
      setError(err.message)
    }
  }

  // Lista lateral: filtra pela busca e agrupa por etiqueta
  const term = search.toLowerCase()
  const filtered = notes
    .filter((n) => n.title.toLowerCase().includes(term) || n.content.toLowerCase().includes(term))
    .sort((a, b) => a.title.localeCompare(b.title))
  const groups = [
    ...tags.map((tag) => ({ key: tag.id, tag, notes: filtered.filter((n) => n.tag_id === tag.id) })),
    { key: 'none', tag: null, notes: filtered.filter((n) => !n.tag_id) },
  ].filter((group) => group.notes.length > 0)

  // Notas que linkam pra nota aberta (backlinks)
  const backlinks =
    selectedId && selectedId !== 'new' && hasTitle
      ? notes.filter(
          (n) =>
            n.id !== selectedId &&
            n.content.toLowerCase().includes(`[[${draft.title.trim().toLowerCase()}]]`),
        )
      : []

  const currentTag = tags.find((t) => t.id === Number(draft.tag_id))

  return (
    <div className="flex h-[calc(100vh-4rem)] gap-4">
      {/* Lista de notas */}
      <aside className="flex w-64 shrink-0 flex-col rounded-2xl border border-rule bg-card">
        <div className="flex flex-col gap-3 p-3">
          <button onClick={() => newNote()} className={buttonClass}>
            + Nova nota
          </button>
          <input
            className="w-full rounded-lg bg-paper px-3 py-2 text-sm outline-none placeholder:text-graphite/60 focus:ring-2 focus:ring-pen/20"
            placeholder="Buscar nas notas"
            value={search}
            onChange={(e) => setSearch(e.target.value)}
          />
        </div>

        <nav className="flex-1 overflow-y-auto px-2 pb-3">
          {groups.map((group) => (
            <div key={group.key} className="mb-3">
              <p className="mb-1 flex items-center gap-1.5 px-2 text-xs font-semibold text-graphite">
                {group.tag && (
                  <span className="h-2 w-2 rounded-full" style={{ backgroundColor: group.tag.color }} />
                )}
                {group.tag ? group.tag.name : 'Sem etiqueta'}
                <span className="ml-auto font-normal tabular-nums">{group.notes.length}</span>
              </p>
              <ul>
                {group.notes.map((note) => (
                  <li key={note.id} className="group/note relative">
                    <button
                      onClick={() => openNote(note)}
                      className={`w-full truncate rounded-md py-1.5 pl-2 pr-8 text-left text-sm ${
                        selectedId === note.id
                          ? 'bg-paper font-semibold text-ink'
                          : 'text-ink/80 hover:bg-paper'
                      } ${note.title ? '' : 'italic text-graphite'}`}
                    >
                      {note.title || 'Sem título'}
                    </button>
                    <button
                      onClick={() => remove(note)}
                      aria-label={`Apagar a nota ${note.title || 'sem título'}`}
                      title="Apagar nota"
                      className="absolute right-1.5 top-1/2 flex h-5 w-5 -translate-y-1/2 items-center justify-center rounded text-graphite opacity-0 hover:bg-red-50 dark:hover:bg-red-950/40 hover:text-red-600 dark:hover:text-red-400 focus:opacity-100 group-hover/note:opacity-100"
                    >
                      <CloseIcon />
                    </button>
                  </li>
                ))}
              </ul>
            </div>
          ))}

          {notes.length === 0 && (
            <p className="px-2 pt-2 text-center text-sm text-graphite">Nenhuma nota ainda.</p>
          )}
        </nav>
      </aside>

      {/* Nota aberta */}
      <section className="flex min-w-0 flex-1 flex-col rounded-2xl border border-rule bg-card">
        {selectedId === null ? (
          <div className="flex flex-1 flex-col items-center justify-center gap-4 text-graphite">
            <p>Escolha uma nota ou crie uma nova.</p>
            <button onClick={() => newNote()} className={buttonClass}>
              Criar nota
            </button>
          </div>
        ) : (
          <>
            {/* Barra de cima */}
            <div className="flex flex-wrap items-center gap-2 border-b border-rule px-4 py-3">
              <select
                aria-label="Etiqueta"
                className="rounded-lg bg-paper px-2 py-1.5 text-sm text-graphite outline-none focus-visible:ring-2 focus-visible:ring-pen"
                value={draft.tag_id}
                onChange={(e) => setDraft({ ...draft, tag_id: e.target.value })}
              >
                <option value="">Sem etiqueta</option>
                {tags.map((tag) => (
                  <option key={tag.id} value={tag.id}>{tag.name}</option>
                ))}
              </select>

              <div className="ml-auto flex rounded-lg bg-paper p-0.5 text-sm">
                {[
                  ['edit', 'Editar'],
                  ['preview', 'Visualizar'],
                ].map(([value, label]) => (
                  <button
                    key={value}
                    onClick={() => setMode(value)}
                    className={`rounded-md px-3 py-1 ${
                      mode === value ? 'bg-card font-semibold text-ink shadow-sm' : 'text-graphite hover:text-ink'
                    }`}
                  >
                    {label}
                  </button>
                ))}
              </div>

              <button
                onClick={save}
                disabled={saving || !hasTitle}
                title={hasTitle ? '' : 'Dê um título à nota antes de salvar'}
                className={buttonClass}
              >
                {saving ? 'Salvando...' : 'Salvar'}
              </button>
            </div>

            {/* Documento */}
            <div className="flex-1 overflow-y-auto">
              <div className="mx-auto max-w-[720px] px-8 pb-20 pt-8">
                {error && (
                  <div className="mb-4">
                    <ErrorMessage>{error}</ErrorMessage>
                  </div>
                )}

                <input
                  className="w-full text-4xl font-extrabold tracking-tight outline-none placeholder:text-graphite/40"
                  placeholder="Título da nota"
                  value={draft.title}
                  onChange={(e) => setDraft({ ...draft, title: e.target.value })}
                  autoFocus={selectedId === 'new'}
                />
                {currentTag && (
                  <div className="mt-3">
                    <TagBadge tag={currentTag} />
                  </div>
                )}

                <div className="mt-6">
                  {mode === 'edit' ? (
                    <textarea
                      className="min-h-[50vh] w-full resize-none font-mono text-[15px] leading-relaxed outline-none placeholder:text-graphite/50"
                      placeholder={'Escreva em Markdown...\n\n# Título\n- item\n- [ ] tarefa\n[[Outra nota]]'}
                      value={draft.content}
                      onChange={(e) => setDraft({ ...draft, content: e.target.value })}
                    />
                  ) : (
                    <div className="markdown">
                      <ReactMarkdown
                        remarkPlugins={[remarkGfm]}
                        components={{
                          a({ href, children }) {
                            if (href?.startsWith('#note-')) {
                              const title = decodeURIComponent(href.slice(6))
                              return (
                                <button
                                  onClick={() => openByTitle(title)}
                                  className="font-medium text-pen underline decoration-pen/30 underline-offset-4 hover:decoration-pen"
                                >
                                  {children}
                                </button>
                              )
                            }
                            return (
                              <a href={href} target="_blank" rel="noreferrer">
                                {children}
                              </a>
                            )
                          },
                        }}
                      >
                        {linkify(draft.content) || '*Nota vazia. Clique em Editar para escrever.*'}
                      </ReactMarkdown>
                    </div>
                  )}
                </div>

                {backlinks.length > 0 && (
                  <div className="mt-16 border-t border-rule pt-4">
                    <p className="mb-2 text-sm font-semibold text-graphite">Mencionada em</p>
                    <ul className="flex flex-col gap-1">
                      {backlinks.map((note) => (
                        <li key={note.id}>
                          <button onClick={() => openNote(note)} className="text-sm text-pen hover:underline">
                            {note.title}
                          </button>
                        </li>
                      ))}
                    </ul>
                  </div>
                )}
              </div>
            </div>
          </>
        )}
      </section>
    </div>
  )
}
