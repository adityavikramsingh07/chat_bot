const BASE = import.meta.env.VITE_API_BASE ?? '/api'

export type Message = { role: 'user' | 'assistant'; content: string; escalated?: boolean }
export type Faq = { id: number; question: string; answer: string }

export class ApiError extends Error {
  constructor(readonly status: number, message: string) {
    super(message)
  }
}

let adminToken = ''
export const setAdminToken = (token: string) => {
  adminToken = token
}

async function request<T>(path: string, init: RequestInit = {}): Promise<T> {
  const headers = new Headers(init.headers)
  if (typeof init.body === 'string') headers.set('Content-Type', 'application/json')
  if (adminToken) headers.set('X-Admin-Token', adminToken)
  const res = await fetch(BASE + path, { ...init, headers })
  if (!res.ok) {
    const body = await res.json().catch(() => null)
    throw new ApiError(res.status, typeof body?.detail === 'string' ? body.detail : 'Please check what you entered.')
  }
  return res.status === 204 ? (undefined as T) : res.json()
}

export const createSession = () => request<{ id: number }>('/sessions', { method: 'POST' })
export const getMessages = (id: number) => request<Message[]>(`/sessions/${id}/messages`)
export const sendMessage = (session_id: number, query: string) =>
  request<{ reply: string; escalated: boolean }>('/chat', {
    method: 'POST',
    body: JSON.stringify({ session_id, query }),
  })

export const listFaqs = () => request<Faq[]>('/faqs')
export const createFaq = (faq: Omit<Faq, 'id'>) =>
  request<Faq>('/faqs', { method: 'POST', body: JSON.stringify(faq) })
export const deleteFaq = (id: number) => request<void>(`/faqs/${id}`, { method: 'DELETE' })
export const uploadFaqs = (file: File) => {
  const body = new FormData()
  body.append('file', file)
  return request<{ added: number }>('/faqs/upload', { method: 'POST', body })
}
