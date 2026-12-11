import { useCallback, useEffect, useState } from 'react'
import { api, routes } from '../api'
import { useTags } from '../hooks'
import TaskCard from '../components/TaskCard'
import TaskForm, { statuses } from '../components/TaskForm'
import { ErrorMessage, buttonClass, inputClass } from '../components/ui'

export default function Tasks() {
  const [tasks, setTasks] = useState([])
  const [error, setError] = useState('')
  const [form, setForm] = useState(null)
  const [search, setSearch] = useState('')
  const [statusFilter, setStatusFilter] = useState('')
  const [tagFilter, setTagFilter] = useState('')
  const { tags } = useTags()

  const load = useCallback(async () => {
    setError('')
    try {
      setTasks(await api(`${routes.tasks}/?limit=500`))
    } catch (err) {
      setError(err.message)
    }
  }, [])

  useEffect(() => {
    load()
  }, [load])

  const visible = tasks
    .filter((task) => task.name.toLowerCase().includes(search.toLowerCase()))
    .filter((task) => !statusFilter || task.status === statusFilter)
    .filter((task) => !tagFilter || task.tag_id === Number(tagFilter))
    .sort((a, b) => {
      // Ordena pelo dia (sem dia vai pro final) e, no mesmo dia, pelo horário
      if (a.day !== b.day) {
        if (!a.day) return 1
        if (!b.day) return -1
        return a.day < b.day ? -1 : 1
      }
      if (!a.start_at) return -1
      if (!b.start_at) return 1
      return new Date(a.start_at) - new Date(b.start_at)
    })

  return (
    <div>
      <header className="mb-6 flex flex-wrap items-center justify-between gap-3">
        <div>
          <h2 className="text-2xl font-bold">Todas as tarefas</h2>
          <p className="text-sm text-graphite">{visible.length} tarefa(s)</p>
        </div>
        <button onClick={() => setForm({})} className={buttonClass}>
          + Nova tarefa
        </button>
      </header>

      <div className="mb-4 grid gap-3 sm:grid-cols-3">
        <input
          className={inputClass}
          placeholder="Buscar pelo nome"
          value={search}
          onChange={(e) => setSearch(e.target.value)}
        />
        <select className={inputClass} value={statusFilter} onChange={(e) => setStatusFilter(e.target.value)}>
          <option value="">Todos os status</option>
          {statuses.map(([value, label]) => (
            <option key={value} value={value}>{label}</option>
          ))}
        </select>
        <select className={inputClass} value={tagFilter} onChange={(e) => setTagFilter(e.target.value)}>
          <option value="">Todas as etiquetas</option>
          {tags.map((tag) => (
            <option key={tag.id} value={tag.id}>{tag.name}</option>
          ))}
        </select>
      </div>

      <ErrorMessage>{error}</ErrorMessage>

      {visible.length === 0 ? (
        <p className="mt-10 text-center text-graphite">Nenhuma tarefa por aqui.</p>
      ) : (
        <div className="grid gap-3 sm:grid-cols-2 xl:grid-cols-3">
          {visible.map((task) => (
            <TaskCard
              key={task.id}
              task={task}
              tags={tags}
              onChange={load}
              onEdit={() => setForm({ task })}
              showDate
            />
          ))}
        </div>
      )}

      {form && (
        <TaskForm
          task={form.task}
          tags={tags}
          onClose={() => setForm(null)}
          onSaved={load}
        />
      )}
    </div>
  )
}
