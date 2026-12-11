import { createContext, useContext, useEffect, useState } from 'react'
import { api, routes } from './api'

const AuthContext = createContext(null)

// Guarda o token e a usuária logada, e deixa isso disponível pra qualquer tela
export function AuthProvider({ children }) {
  const [token, setToken] = useState(() => localStorage.getItem('token'))
  const [user, setUser] = useState(null)

  // Quando a API responde 401, o api.js dispara o evento "logout"
  useEffect(() => {
    function handleLogout() {
      setToken(null)
      setUser(null)
    }
    window.addEventListener('logout', handleLogout)
    return () => window.removeEventListener('logout', handleLogout)
  }, [])

  // Sempre que tiver token, busca os dados da usuária
  useEffect(() => {
    if (!token) return
    api(`${routes.users}/me`)
      .then(setUser)
      .catch(() => {})
  }, [token])

  async function login(email, password) {
    const data = await api(`${routes.users}/token`, {
      method: 'POST',
      form: { username: email, password },
    })
    localStorage.setItem('token', data.access_token)
    setToken(data.access_token)
  }

  function logout() {
    localStorage.removeItem('token')
    setToken(null)
    setUser(null)
  }

  return (
    <AuthContext.Provider value={{ token, user, setUser, login, logout }}>
      {children}
    </AuthContext.Provider>
  )
}

export function useAuth() {
  return useContext(AuthContext)
}