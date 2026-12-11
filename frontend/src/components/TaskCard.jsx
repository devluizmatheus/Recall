import { useState } from 'react'
import { api, routes } from '../api'
import { durationLabel, formatDate, formatRange, parseDay } from '../dates'
import { statuses } from './TaskForm'

const priorityLabels = {
  medium: { text: 'Média', className: 'text-amber-600 dark:text-amber-400' },
  high: { text: 'Alta', className: 'text-red-600 dark:text-red-400' },
}

function CheckIcon() {
  return (
    <svg viewBox="0 0 16 16" className="h-2.5 w-2.5" fill="none" stroke="currentColor" strokeWidth="3" aria-hidden="true">
      <path d="M3 8.5l3 3 7-7" strokeLinecap="round" strokeLinejoin="round" />
    </svg>
  )
}

// Card de uma tarefa, com o checklist dentro
export default function TaskCard({ task, tags, onChange, onEdit, showDate = false }) {
  const [newItem, setNewItem] = useState('')
  const [editingItem, setEditingItem] = useState(null) // { id, text } do item sendo editado
  const [error, setError] = useState('')

  const tag = tags.find((t) => t.id === task.tag_id)
  const stripe = tag?.color ?? 'var(--color-rule)'
  const checkColor = tag?.color ?? 'var(--color-pen)'
  const items = task.checklist_items ?? []
  const doneCount = items.filter((item) => item.done).length
  const progress = items.length ? Math.round((doneCount / items.length) * 100) : 0
  const isDone = task.status === 'done'
  const priority = priorityLabels[task.priority]

  // Envolve as chamadas pra mostrar o erro no card e recarregar a tela
  async function run(action) {
    setError('')
    try {
      await action()
      onChange()
    } catch (err) {
      setError(err.message)
    }
  }

  function changeStatus(status) {
    run(() =>
      api(`${routes.tasks}/${task.id}`, {
        method: 'PUT',
        body: {
          name: task.name,
          text: task.text,
          day: task.day,
          start_at: task.start_at,
          end_at: task.end_at,
          priority: task.priority,
          status,
          tag_id: task.tag_id,
        },
      }),
    )
  }

  function deleteTask() {
    if (!window.confirm(`Apagar a tarefa "${task.name}"?`)) return
    run(() => api(`${routes.tasks}/${task.id}`, { method: 'DELETE' }))
  }

  function toggleItem(item) {
    run(() =>
      api(`${routes.checklist}/${item.id}`, {
        method: 'PATCH',
        body: { done: !item.done },
      }),
    )
  }

  // Salva o texto novo do item (Enter ou clicar fora)
  function saveItem() {
    if (!editingItem) return
    const text = editingItem.text.trim()
    const original = items.find((item) => item.id === editingItem.id)
    setEditingItem(null)
    if (!text || text === original?.text) return
    run(() =>
      api(`${routes.checklist}/${editingItem.id}`, {
        method: 'PATCH',
        body: { text },
      }),
    )
  }

  function deleteItem(item) {
    run(() => api(`${routes.checklist}/${item.id}`, { method: 'DELETE' }))
  }

  function addItem(event) {
    event.preventDefault()
    if (!newItem.trim()) return
    run(async () => {
      await api(`${routes.checklist}/`, {
        method: 'POST',
        body: { text: newItem.trim(), task_id: task.id },
      })
      setNewItem('')
    })
  }

  return (
    <article
      className={`group/card min-w-0 rounded-xl border bg-card py-2.5 pl-4 pr-2.5 text-sm ${
        task.is_overdue ? 'border-red-200 dark:border-red-900' : 'border-rule'
      } ${isDone ? 'opacity-70' : ''}`}
      style={{ boxShadow: `inset 4px 0 0 ${stripe}` }}
    >
      {/* Linha do título: concluir, nome e apagar */}
      <div className="flex items-start gap-2">
        <button
          onClick={() => changeStatus(isDone ? 'pending' : 'done')}
          aria-label={isDone ? 'Marcar como pendente' : 'Marcar como concluída'}
          className={`mt-0.5 flex h-4 w-4 shrink-0 items-center justify-center rounded-full border-2 ${
            isDone ? 'border-pen bg-pen text-white' : 'border-graphite/40 hover:border-pen'
          }`}
        >
          {isDone && <CheckIcon />}
        </button>

        <button
          onClick={onEdit}
          className={`min-w-0 flex-1 text-left font-semibold leading-snug [overflow-wrap:anywhere] hover:text-pen ${
            isDone ? 'text-graphite line-through' : ''
          }`}
        >
          {task.name}
        </button>

        <button
          onClick={deleteTask}
          aria-label="Apagar tarefa"
          className="text-graphite/40 opacity-0 hover:text-red-600 dark:hover:text-red-400 focus:opacity-100 group-hover/card:opacity-100"
        >
          ✕
        </button>
      </div>

      {/* Horário, etiqueta, prioridade e atraso */}
      <div className="mt-1.5 flex flex-wrap items-center gap-x-2.5 gap-y-1 pl-6 text-xs">
        {showDate && task.day && (
          <span className="tabular-nums text-graphite">{formatDate(parseDay(task.day))}</span>
        )}
        {task.start_at && (
          <span className="tabular-nums text-graphite">
            <span className="font-medium text-ink">{formatRange(task.start_at, task.end_at)}</span>
            {task.end_at && ` (${durationLabel(task.start_at, task.end_at)})`}
          </span>
        )}
        {tag && (
          <span className="font-medium" style={{ color: tag.color }}>
            {tag.name}
          </span>
        )}
        {priority && <span className={`font-medium ${priority.className}`}>{priority.text}</span>}
        {task.is_overdue && <span className="font-semibold text-red-600 dark:text-red-400">Atrasada</span>}
      </div>

      <div className="pl-6">
        <select
          value={task.status}
          onChange={(e) => changeStatus(e.target.value)}
          aria-label="Status"
          className="mt-2 w-full cursor-pointer rounded-md bg-paper px-2 py-1 text-xs text-graphite outline-none focus-visible:ring-2 focus-visible:ring-pen"
        >
          {statuses.map(([value, label]) => (
            <option key={value} value={value}>{label}</option>
          ))}
        </select>

        {/* Checklist */}
        <div className="mt-2.5">
          {items.length > 0 && (
            <div className="mb-1.5 flex items-center gap-2">
              <div className="h-1 flex-1 overflow-hidden rounded-full bg-rule">
                <div
                  className="h-full rounded-full transition-[width] duration-300"
                  style={{ width: `${progress}%`, backgroundColor: tag?.color ?? 'var(--color-pen)' }}
                />
              </div>
              <span className="text-[11px] tabular-nums text-graphite">
                {doneCount}/{items.length}
              </span>
            </div>
          )}

          <ul className="flex flex-col gap-1">
            {items.map((item) => (
              <li key={item.id} className="group/item flex items-start gap-2 text-[13px] leading-snug">
                <button
                  type="button"
                  role="checkbox"
                  aria-checked={item.done}
                  aria-label={item.text}
                  onClick={() => toggleItem(item)}
                  className={`mt-px flex h-4 w-4 shrink-0 items-center justify-center rounded-[5px] border-[1.5px] text-white transition-colors focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-pen ${
                    item.done ? '' : 'border-graphite/35 bg-card hover:border-graphite/70'
                  }`}
                  style={item.done ? { backgroundColor: checkColor, borderColor: checkColor } : undefined}
                >
                  {item.done && <CheckIcon />}
                </button>
                {editingItem?.id === item.id ? (
                  <input
                    autoFocus
                    value={editingItem.text}
                    onChange={(e) => setEditingItem({ ...editingItem, text: e.target.value })}
                    onBlur={saveItem}
                    onKeyDown={(e) => {
                      if (e.key === 'Enter') e.currentTarget.blur()
                      if (e.key === 'Escape') setEditingItem(null)
                    }}
                    aria-label="Editar item"
                    className="min-w-0 flex-1 rounded bg-paper px-1 outline-none ring-1 ring-pen/40"
                  />
                ) : (
                  <span
                    onClick={() => setEditingItem({ id: item.id, text: item.text })}
                    title="Clique para editar"
                    className={`min-w-0 flex-1 cursor-text rounded px-1 -mx-1 [overflow-wrap:anywhere] hover:bg-paper ${
                      item.done ? 'text-graphite/70 line-through decoration-graphite/40' : ''
                    }`}
                  >
                    {item.text}
                  </span>
                )}
                <button
                  onClick={() => deleteItem(item)}
                  aria-label={`Apagar item ${item.text}`}
                  className="text-xs text-graphite/40 opacity-0 hover:text-red-600 dark:hover:text-red-400 focus:opacity-100 group-hover/item:opacity-100"
                >
                  ✕
                </button>
              </li>
            ))}
          </ul>

          <form onSubmit={addItem} className="mt-1">
            <input
              value={newItem}
              onChange={(e) => setNewItem(e.target.value)}
              placeholder="Adicionar item"
              className="w-full rounded px-1 py-0.5 text-xs outline-none placeholder:text-graphite/50 focus:bg-paper"
            />
          </form>
        </div>
      </div>

      {error && <p className="mt-2 pl-6 text-xs text-red-600 dark:text-red-400">{error}</p>}
    </article>
  )
}
