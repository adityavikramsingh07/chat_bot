import React, { useEffect, useRef, useState } from 'react'
import MessageBubble, { Message } from './MessageBubble'
import { createSession } from '../api/chatApi'
import { sendMessage } from '../api/chatApi'

export default function ChatBox() {
	const [sessionId, setSessionId] = useState<number | null>(null)
	const [input, setInput] = useState('')
	const [messages, setMessages] = useState<Message[]>([])
	const [sending, setSending] = useState(false)
	const listRef = useRef<HTMLDivElement | null>(null)

	useEffect(() => {
		(async () => {
			const stored = localStorage.getItem('session_id')
			if (stored) {
				setSessionId(Number(stored))
			} else {
				const session = await createSession()
				setSessionId(session.id)
				localStorage.setItem('session_id', String(session.id))
			}
		})()
	}, [])

	useEffect(() => {
		if (listRef.current) {
			listRef.current.scrollTop = listRef.current.scrollHeight
		}
	}, [messages])

	async function onSend(e?: React.FormEvent) {
		e?.preventDefault()
		if (!input.trim() || sessionId == null || sending) return
		setSending(true)
		const userMsg: Message = { role: 'user', content: input }
		setMessages(prev => [...prev, userMsg])
		setInput('')
		try {
			const resp = await sendMessage(sessionId, userMsg.content)
			const botMsg: Message = { role: 'assistant', content: resp.reply, escalated: resp.escalated }
			setMessages(prev => [...prev, botMsg])
		} catch (err) {
			setMessages(prev => [...prev, { role: 'assistant', content: "I'm forwarding this to our human support team.\n\n(Internal note: API request failed)", escalated: true }])
		} finally {
			setSending(false)
		}
	}

	function onResetSession() {
		localStorage.removeItem('session_id')
		setSessionId(null)
		setMessages([])
		createSession().then(s => {
			setSessionId(s.id)
			localStorage.setItem('session_id', String(s.id))
		})
	}

	return (
		<div className="border rounded-lg bg-white">
			<div ref={listRef} className="h-[60vh] overflow-auto p-4">
				{messages.map((m, i) => (
					<MessageBubble key={i} message={m} />
				))}
				{messages.length === 0 && (
					<p className="text-sm text-gray-500">Ask a question to get started.</p>
				)}
			</div>
			<form onSubmit={onSend} className="flex items-center gap-2 p-3 border-t">
				<input value={input} onChange={e => setInput(e.target.value)} placeholder="Type your message..." className="flex-1 border rounded px-3 py-2 text-sm" />
				<button type="submit" disabled={sending} className="bg-blue-600 text-white text-sm px-4 py-2 rounded disabled:opacity-50">{sending ? 'Sending...' : 'Send'}</button>
				<button type="button" onClick={onResetSession} className="text-sm text-gray-600">New session</button>
			</form>
		</div>
	)
}
