// Funções de data usadas nas telas

// Segunda-feira da semana de uma data, à meia-noite (horário local)
export function startOfWeek(date) {
  const monday = new Date(date)
  monday.setHours(0, 0, 0, 0)
  monday.setDate(monday.getDate() - ((monday.getDay() + 6) % 7))
  return monday
}

export function addDays(date, days) {
  const result = new Date(date)
  result.setDate(result.getDate() + days)
  return result
}

// Data no formato AAAA-MM-DD, no horário local
export function toISODate(date) {
  return date.toLocaleDateString('en-CA')
}

export function sameDay(a, b) {
  return (
    a.getFullYear() === b.getFullYear() &&
    a.getMonth() === b.getMonth() &&
    a.getDate() === b.getDate()
  )
}

// Lê um dia "AAAA-MM-DD" como data local.
// (new Date('2026-12-09') leria em UTC e poderia cair no dia anterior)
export function parseDay(value) {
  const [year, month, day] = value.split('-').map(Number)
  return new Date(year, month - 1, day)
}

// Data da API -> valor do <input type="time"> (HH:MM, horário local)
export function toTimeInput(iso) {
  if (!iso) return ''
  const date = new Date(iso)
  const pad = (n) => String(n).padStart(2, '0')
  return `${pad(date.getHours())}:${pad(date.getMinutes())}`
}

// Junta o dia e a hora do formulário e converte pra mandar pra API (UTC)
export function combineDateTime(day, time) {
  return day && time ? new Date(`${day}T${time}`).toISOString() : null
}

// "13:00 – 16:00" (ou só "13:00", se não tiver fim)
export function formatRange(start, end) {
  if (!start) return ''
  return end ? `${formatTime(start)} – ${formatTime(end)}` : formatTime(start)
}

// "3h", "1h30", "45min"
export function durationLabel(start, end) {
  if (!start || !end) return ''
  const minutes = Math.round((new Date(end) - new Date(start)) / 60000)
  const hours = Math.floor(minutes / 60)
  const rest = minutes % 60
  if (!hours) return `${rest}min`
  return rest ? `${hours}h${String(rest).padStart(2, '0')}` : `${hours}h`
}

export function formatTime(iso) {
  return new Date(iso).toLocaleTimeString('pt-BR', {
    hour: '2-digit',
    minute: '2-digit',
  })
}

export function formatDate(date) {
  return new Date(date).toLocaleDateString('pt-BR', {
    day: '2-digit',
    month: '2-digit',
  })
}

// "Seg", "Ter", "Qua"...
export function weekdayShort(date) {
  const name = date.toLocaleDateString('pt-BR', { weekday: 'short' }).replace('.', '')
  return name.charAt(0).toUpperCase() + name.slice(1)
}

// "7 a 13 de dezembro" ou "29 de dezembro a 4 de janeiro"
export function weekRangeLabel(start, end) {
  const month = (date) => date.toLocaleDateString('pt-BR', { month: 'long' })
  if (start.getMonth() === end.getMonth()) {
    return `${start.getDate()} a ${end.getDate()} de ${month(end)}`
  }
  return `${start.getDate()} de ${month(start)} a ${end.getDate()} de ${month(end)}`
}

export function weekdayName(date) {
  const name = date.toLocaleDateString('pt-BR', { weekday: 'long' })
  return name.charAt(0).toUpperCase() + name.slice(1)
}