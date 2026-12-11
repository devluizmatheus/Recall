import { NavLink, Outlet } from 'react-router-dom'
import { useAuth } from '../auth'
import { useTheme } from '../theme'
import { MoonIcon, SunIcon } from './ThemeToggle'
import { Avatar } from './ui'

const links = [
  ['/', 'Semana'],
  ['/tarefas', 'Tarefas'],
  ['/notas', 'Notas'],
  ['/etiquetas', 'Etiquetas'],
  ['/perfil', 'Perfil'],
]

export default function Layout() {
  const { user, logout } = useAuth()
  const { theme, toggleTheme } = useTheme()

  return (
    <div className="flex min-h-screen bg-paper text-ink">
      <aside className="sticky top-0 flex h-screen w-56 shrink-0 flex-col border-r border-rule bg-card px-4 py-6">
        <p className="mb-10 px-3 text-2xl font-extrabold tracking-tight">
          <span className="highlight">Recall</span>
        </p>

        <nav className="flex flex-col gap-0.5">
          {links.map(([to, label]) => (
            <NavLink
              key={to}
              to={to}
              end
              className={({ isActive }) =>
                `relative rounded-lg px-3 py-2 text-[15px] outline-none focus-visible:ring-2 focus-visible:ring-pen ${
                  isActive
                    ? 'bg-paper font-semibold text-ink before:absolute before:inset-y-2 before:left-0 before:w-1 before:rounded-full before:bg-pen'
                    : 'text-graphite hover:bg-paper hover:text-ink'
                }`
              }
            >
              {label}
            </NavLink>
          ))}
        </nav>

        <button
          onClick={toggleTheme}
          className="mt-auto mb-3 flex items-center gap-2.5 rounded-lg px-3 py-2 text-[15px] text-graphite outline-none hover:bg-paper hover:text-ink focus-visible:ring-2 focus-visible:ring-pen"
        >
          {theme === 'dark' ? <SunIcon /> : <MoonIcon />}
          {theme === 'dark' ? 'Tema claro' : 'Tema escuro'}
        </button>

        <div className="flex items-center gap-3 border-t border-rule px-1 pt-4">
          <Avatar user={user} />
          <div className="min-w-0 flex-1">
            <p className="truncate text-sm font-semibold">{user?.name}</p>
            <button onClick={logout} className="text-xs text-graphite hover:text-red-600 dark:hover:text-red-400">
              Sair
            </button>
          </div>
        </div>
      </aside>

      <main className="min-w-0 flex-1 px-8 py-8">
        <Outlet />
      </main>
    </div>
  )
}
