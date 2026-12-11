import { useState } from 'react'
import { api, routes } from '../api'
import { combineDateTime, toISODate, toTimeInput } from '../dates'
import {
  ErrorMessage,
  Modal,
  buttonClass,
  inputClass,
  secondaryButtonClass,
} from './ui'

const priorities = [
  ['low', 'Baixa'],
  ['medium', 'Média'],
  ['high', 'Alta'],
]

export const statuses = [
  ['pending', 'Pendente'],
  ['in_progress', 'Em andamento'],
  ['done', 'Concluída'],
]

// Formulário pra criar (sem "task") ou editar (com "task") uma tarefa
export default function TaskForm({ task, defaultDate, tags, onClose, onSaved }) {
  const [name, setName] = useState(task?.name ?? '')
  const [text, setText] = useState(task?.text ?? '')
  const [day, setDay] = useState(
    task ? (task.day ?? '') : defaultDate ? toISODate(defaultDate) : '',
  )
  const [startTime, setStartTime] = useState(task ? toTimeInput(task.start_at) : '')
  const [endTime, setEndTime] = useState(task ? toTimeInput(task.end_at) : '')
  const [priority, setPriority] = useState(task?.priority ?? 'low')
  const [status, setStatus] = useState(task?.status ?? 'pending')
  const [tagId, setTagId] = useState(task?.tag_id ?? '')
  const [error, setError] = useState('')
  const [saving, setSaving] = useState(false)

  async function handleSubmit(event) {
    event.preventDefault()
    setError('')

    // Conferências rápidas antes de mandar pra API.
    // O horário é opcional, mas, se tiver início, precisa ter fim (e vice-versa).
    if (endTime && !startTime) {
      setError('Escolha o horário de início.')
      return
    }
    if (startTime && !endTime) {
      setError('Escolha o horário de fim.')
      return
    }
    if (startTime && endTime && endTime <= startTime) {
      setError('O fim precisa ser depois do início.')
      return
    }

    setSaving(true)

    const body = {
      name,
      text,
      day: day || null,
      start_at: combineDateTime(day, startTime),
      end_at: combineDateTime(day, endTime),
      priority,
      status,
      tag_id: tagId ? Number(tagId) : null,
    }

    try {
      if (task) {
        await api(`${routes.tasks}/${task.id}`, { method: 'PUT', body })
      } else {
        await api(`${routes.tasks}/`, { method: 'POST', body })
      }
      onSaved()
      onClose()
    } catch (err) {
      setError(err.message)
    } finally {
      setSaving(false)
    }
  }

  return (
    <Modal title={task ? 'Editar tarefa' : 'Nova tarefa'} onClose={onClose}>
      <form onSubmit={handleSubmit} className="flex flex-col gap-3">
        <input
          className={inputClass}
          placeholder="Nome da tarefa"
          value={name}
          onChange={(e) => setName(e.target.value)}
          required
          autoFocus
        />
        <textarea
          className={`${inputClass} min-h-24`}
          placeholder="Descrição"
          value={text}
          onChange={(e) => setText(e.target.value)}
        />

        <div className="grid grid-cols-3 gap-3">
          <label className="text-xs font-medium text-graphite">
            Dia
            <input
              type="date"
              className={`${inputClass} mt-1`}
              value={day}
              onChange={(e) => {
                setDay(e.target.value)
                if (!e.target.value) {
                  setStartTime('')
                  setEndTime('')
                }
              }}
            />
          </label>
          <label className="text-xs font-medium text-graphite">
            Início
            <input
              type="time"
              className={`${inputClass} mt-1`}
              value={startTime}
              onChange={(e) => setStartTime(e.target.value)}
              disabled={!day}
            />
          </label>
          <label className="text-xs font-medium text-graphite">
            Fim
            <input
              type="time"
              className={`${inputClass} mt-1`}
              value={endTime}
              onChange={(e) => setEndTime(e.target.value)}
              disabled={!day}
            />
          </label>
        </div>
        <p className="-mt-1 text-xs text-graphite">
          O horário é opcional. Sem ele, a tarefa fica só no dia.
        </p>

        <div className="grid grid-cols-3 gap-3">
          <label className="text-xs font-medium text-graphite">
            Prioridade
            <select
              className={`${inputClass} mt-1`}
              value={priority}
              onChange={(e) => setPriority(e.target.value)}
            >
              {priorities.map(([value, label]) => (
                <option key={value} value={value}>{label}</option>
              ))}
            </select>
          </label>

          <label className="text-xs font-medium text-graphite">
            Status
            <select
              className={`${inputClass} mt-1`}
              value={status}
              onChange={(e) => setStatus(e.target.value)}
            >
              {statuses.map(([value, label]) => (
                <option key={value} value={value}>{label}</option>
              ))}
            </select>
          </label>

          <label className="text-xs font-medium text-graphite">
            Etiqueta
            <select
              className={`${inputClass} mt-1`}
              value={tagId}
              onChange={(e) => setTagId(e.target.value)}
            >
              <option value="">Nenhuma</option>
              {tags.map((tag) => (
                <option key={tag.id} value={tag.id}>{tag.name}</option>
              ))}
            </select>
          </label>
        </div>

        <ErrorMessage>{error}</ErrorMessage>

        <div className="mt-2 flex justify-end gap-2">
          <button type="button" onClick={onClose} className={secondaryButtonClass}>
            Cancelar
          </button>
          <button type="submit" disabled={saving} className={buttonClass}>
            {saving ? 'Salvando...' : 'Salvar'}
          </button>
        </div>
      </form>
    </Modal>
  )
}