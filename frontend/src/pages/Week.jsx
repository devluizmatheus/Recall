import { useCallback, useEffect, useState } from 'react'
import { api, routes } from '../api'
import {
  addDays,
  sameDay,
  startOfWeek,
  toISODate,
  weekRangeLabel,
  weekdayShort,
} from '../dates'
import { useTags } from '../hooks'
import TaskCard from '../components/TaskCard'
import TaskForm from '../components/TaskForm'
import { ErrorMessage } from '../components/ui'

function Chevron({ direction }) {
  return (
    <svg viewBox="0 0 20 20" className="h-4 w-4" fill="none" stroke="currentColor" strokeWidth="2" aria-hidden="true">
      <path d={direction === 'left' ? 'M12 5l-5 5 5 5' : 'M8 5l5 5-5 5'} strokeLinecap="round" strokeLinejoin="round" />
    </svg>
  )
}

function PlusIcon() {
  return (
    <svg viewBox="0 0 16 16" className="h-3 w-3" fill="none" stroke="currentColor" strokeWidth="2.5" aria-hidden="true">
      <path d="M8 3v10M3 8h10" strokeLinecap="round" />
    </svg>
  )
}

const navButton =
  'flex h-8 items-center justify-center rounded-full text-sm font-medium text-graphite hover:bg-paper hover:text-ink focus-visible:outline-2 focus-visible:outline-pen'

export default function Week() {
  const [weekStart, setWeekStart] = useState(() => startOfWeek(new Date()))
  const [tasks, setTasks] = useState([])
  const [error, setError] = useState('')
  const [form, setForm] = useState(null) // { task } pra editar, { date } pra criar
  const { tags } = useTags()

  const days = Array.from({ length: 7 }, (_, i) => addDays(weekStart, i))
  const today = new Date()
  const todayStart = new Date(today.getFullYear(), today.getMonth(), today.getDate())
  const isCurrentWeek = sameDay(weekStart, startOfWeek(today))

  const load = useCallback(async () => {
    setError('')
    try {
      const start = toISODate(weekStart)
      const end = toISODate(addDays(weekStart, 6))
      setTasks(await api(`${routes.tasks}/?start=${start}&end=${end}&limit=500`))
    } catch (err) {
      setError(err.message)
    }
  }, [weekStart])

  useEffect(() => {
    load()
  }, [load])

  // Separa as tarefas do dia: primeiro as sem horário, depois as com horário
  function tasksOf(day) {
    const ofDay = tasks.filter((task) => task.day === toISODate(day))
    return {
      untimed: ofDay.filter((task) => !task.start_at),
      timed: ofDay
        .filter((task) => task.start_at)
        .sort((a, b) => new Date(a.start_at) - new Date(b.start_at)),
    }
  }

  return (
    <div>
      <header className="mb-8 flex flex-wrap items-end justify-between gap-4">
        <div>
          <h1 className="text-3xl font-extrabold tracking-tight">Semana</h1>
          <p className="mt-1 text-graphite">{weekRangeLabel(days[0], days[6])}</p>
        </div>

        <div className="flex items-center gap-1 rounded-full border border-rule bg-card p-1">
          <button
            onClick={() => setWeekStart(addDays(weekStart, -7))}
            aria-label="Semana anterior"
            className={`${navButton} w-8`}
          >
            <Chevron direction="left" />
          </button>
          <button
            onClick={() => setWeekStart(startOfWeek(new Date()))}
            disabled={isCurrentWeek}
            className={`${navButton} px-3 disabled:text-graphite/40 disabled:hover:bg-transparent`}
          >
            Hoje
          </button>
          <button
            onClick={() => setWeekStart(addDays(weekStart, 7))}
            aria-label="Próxima semana"
            className={`${navButton} w-8`}
          >
            <Chevron direction="right" />
          </button>
        </div>
      </header>

      <ErrorMessage>{error}</ErrorMessage>

      <div className="overflow-x-auto pb-4">
        <div className="grid h-[calc(100vh-12rem)] min-h-[32rem] min-w-[1100px] grid-cols-7 overflow-hidden rounded-2xl border border-rule bg-card">
          {days.map((day, index) => {
            const isToday = sameDay(day, today)
            const isPast = day < todayStart
            const { untimed, timed } = tasksOf(day)
            const total = untimed.length + timed.length

            return (
              <section
                key={day.toISOString()}
                className={`flex min-h-0 min-w-0 flex-col ${index > 0 ? 'border-l border-rule' : ''} ${
                  isToday ? 'bg-highlight/10 dark:bg-highlight/15' : ''
                }`}
              >
                <header className="flex items-baseline gap-2 border-b border-rule px-3 pb-3 pt-4">
                  <span
                    className={`text-3xl font-extrabold leading-none tabular-nums ${
                      isToday ? 'highlight' : isPast ? 'text-graphite/50' : ''
                    }`}
                  >
                    {day.getDate()}
                  </span>
                  <span className={`text-sm font-medium ${isToday ? 'text-ink' : 'text-graphite'}`}>
                    {weekdayShort(day)}
                  </span>
                  {total > 0 && (
                    <span className="ml-auto text-xs tabular-nums text-graphite">{total}</span>
                  )}
                </header>

                <div className="flex min-h-0 flex-1 flex-col gap-2 overflow-y-auto overflow-x-hidden p-2">
                  {untimed.length > 0 && timed.length > 0 && (
                    <p className="px-1 text-xs font-medium text-graphite">Sem horário</p>
                  )}
                  {untimed.map((task) => (
                    <TaskCard
                      key={task.id}
                      task={task}
                      tags={tags}
                      onChange={load}
                      onEdit={() => setForm({ task })}
                    />
                  ))}

                  {untimed.length > 0 && timed.length > 0 && (
                    <p className="mt-1 px-1 text-xs font-medium text-graphite">Com horário</p>
                  )}
                  {timed.map((task) => (
                    <TaskCard
                      key={task.id}
                      task={task}
                      tags={tags}
                      onChange={load}
                      onEdit={() => setForm({ task })}
                    />
                  ))}

                  <button
                    onClick={() => setForm({ date: day })}
                    className="group/add flex w-full shrink-0 items-center gap-2 rounded-xl border border-dashed border-graphite/25 bg-card/80 px-3 py-2.5 text-sm font-medium text-graphite hover:border-pen hover:bg-card hover:text-pen focus-visible:outline-2 focus-visible:outline-pen"
                  >
                    <span className="flex h-5 w-5 items-center justify-center rounded-full bg-paper text-graphite group-hover/add:bg-pen group-hover/add:text-white">
                      <PlusIcon />
                    </span>
                    Nova tarefa
                  </button>
                </div>
              </section>
            )
          })}
        </div>
      </div>

      {form && (
        <TaskForm
          task={form.task}
          defaultDate={form.date}
          tags={tags}
          onClose={() => setForm(null)}
          onSaved={load}
        />
      )}
    </div>
  )
}
