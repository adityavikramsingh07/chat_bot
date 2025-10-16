import axios from 'axios'

const API_BASE = import.meta.env.VITE_API_BASE || 'http://127.0.0.1:8000/api'

type FAQ = { id: number; question: string; answer: string }

export async function listFaqs(): Promise<FAQ[]> {
	const { data } = await axios.get(`${API_BASE}/faqs`)
	return data
}

export async function createFaq(faq: { question: string; answer: string }): Promise<FAQ> {
	const { data } = await axios.post(`${API_BASE}/faqs`, faq)
	return data
}

export async function deleteFaq(id: number): Promise<{ deleted: boolean }> {
	const { data } = await axios.delete(`${API_BASE}/faqs/${id}`)
	return data
}

export async function uploadFaqs(file: File): Promise<void> {
	const form = new FormData()
	form.append('file', file)
	await axios.post(`${API_BASE}/faqs/upload`, form, { headers: { 'Content-Type': 'multipart/form-data' } })
}
