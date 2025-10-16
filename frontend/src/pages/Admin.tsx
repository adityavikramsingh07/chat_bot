import React, { useEffect, useState } from 'react'
import FileUploader from '../components/FileUploader'
import { listFaqs, createFaq, deleteFaq } from '../api/faqApi'

type FAQ = { id: number; question: string; answer: string }

export default function Admin() {
	const [faqs, setFaqs] = useState<FAQ[]>([])
	const [q, setQ] = useState('')
	const [a, setA] = useState('')

	async function refresh() {
		const items = await listFaqs()
		setFaqs(items)
	}

	useEffect(() => { refresh() }, [])

	async function addOne() {
		if (!q.trim() || !a.trim()) return
		await createFaq({ question: q, answer: a })
		setQ(''); setA('')
		refresh()
	}

	async function del(id: number) {
		await deleteFaq(id)
		refresh()
	}

	return (
		<div className="space-y-6">
			<h1 className="text-xl font-semibold">Admin: FAQs</h1>
			<div className="border rounded p-4 bg-white space-y-3">
				<h2 className="font-medium">Upload JSON/CSV</h2>
				<FileUploader />
			</div>
			<div className="border rounded p-4 bg-white space-y-3">
				<h2 className="font-medium">Add FAQ</h2>
				<div className="flex gap-2">
					<input className="border rounded px-2 py-1 flex-1" placeholder="Question" value={q} onChange={e=>setQ(e.target.value)} />
					<input className="border rounded px-2 py-1 flex-1" placeholder="Answer" value={a} onChange={e=>setA(e.target.value)} />
					<button className="bg-blue-600 text-white px-3 py-1 rounded" onClick={addOne}>Add</button>
				</div>
			</div>
			<div className="border rounded p-4 bg-white">
				<h2 className="font-medium mb-2">Existing FAQs</h2>
				<ul className="space-y-2">
					{faqs.map(f => (
						<li key={f.id} className="flex items-start justify-between gap-2">
							<div>
								<p className="font-medium">{f.question}</p>
								<p className="text-sm text-gray-600">{f.answer}</p>
							</div>
							<button className="text-red-600 text-sm" onClick={()=>del(f.id)}>Delete</button>
						</li>
					))}
				</ul>
			</div>
		</div>
	)
}
