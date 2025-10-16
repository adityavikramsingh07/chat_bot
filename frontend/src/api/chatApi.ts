import axios from 'axios'

const API_BASE = import.meta.env.VITE_API_BASE || 'http://127.0.0.1:8000/api'

export async function createSession(): Promise<{ id: number }> {
	const { data } = await axios.post(`${API_BASE}/sessions`)
	return data
}

export async function sendMessage(session_id: number, query: string): Promise<{ reply: string; escalated: boolean }> {
	const { data } = await axios.post(`${API_BASE}/chat`, { session_id, query })
	return data
}
