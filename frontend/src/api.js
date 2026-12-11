// Endereço da API. Dá pra trocar criando um arquivo .env com VITE_API_URL=...
export const API_URL = import.meta.env.VITE_API_URL ?? 'http://127.0.0.1:8000'

// Monta o endereço completo de uma imagem salva no back ("/media/icons/abc.png")
export function mediaUrl(path) {
  return path ? `${API_URL}${path}` : null
}

// Prefixos das rotas do back. Se mudar algum router, ajuste aqui.
export const routes = {
  users: '/users',
  tags: '/tags',
  tasks: '/task',
  notes: '/notes',
  checklist: '/checklist',
}

export class ApiError extends Error {
  constructor(message, status) {
    super(message)
    this.status = status
  }
}

// Transforma o "detail" das respostas de erro do FastAPI numa mensagem legível
function errorMessage(data) {
  if (!data?.detail) return 'Algo deu errado. Tente de novo.'
  if (typeof data.detail === 'string') return data.detail
  if (Array.isArray(data.detail)) {
    return data.detail
      .map((error) => error.msg.replace(/^Value error, /, ''))
      .join(' ')
  }
  return 'Algo deu errado. Tente de novo.'
}

// Função única pra chamar a API: coloca o token e trata os erros
export async function api(path, { method = 'GET', body, form, formData } = {}) {
  const headers = {}
  const token = localStorage.getItem('token')

  if (token) headers.Authorization = `Bearer ${token}`

  let payload
  if (formData) {
    // Upload de arquivo: o navegador monta o cabeçalho multipart sozinho
    payload = formData
  } else if (form) {
    // O login (OAuth2) recebe os dados como formulário, não como JSON
    payload = new URLSearchParams(form)
  } else if (body !== undefined) {
    headers['Content-Type'] = 'application/json'
    payload = JSON.stringify(body)
  }

  const response = await fetch(`${API_URL}${path}`, {
    method,
    headers,
    body: payload,
  })

  // Token vencido ou inválido: desloga
  if (response.status === 401 && token) {
    localStorage.removeItem('token')
    window.dispatchEvent(new Event('logout'))
  }

  const data = await response.json().catch(() => null)

  if (!response.ok) {
    throw new ApiError(errorMessage(data), response.status)
  }

  return data
}