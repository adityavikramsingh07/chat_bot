import { useCallback, useEffect, useRef, useState } from 'react'
import type { FormEvent } from 'react'
import { ApiError, createSession, getMessages, sendMessage } from '../api'
import type { Message } from '../api'

const KEY = 'support_session'
const EXAMPLES = ['How do I get a refund?', 'Where is my order?', 'I forgot my password']

const store = {
  get: () => {
    try {
      return Number(localStorage.getItem(KEY)) || null
    } catch {
      return null
    }
  },
  set: (id: number) => {
    try {
      localStorage.setItem(KEY, String(id))
    } catch {
      /* private window: the chat still works, it just won't survive a refresh */
    }
  },
}

export default function Chat() {
  const [session, setSession] = useState<number | null>(null)
  const [messages, setMessages] = useState<Message[]>([])
  const [input, setInput] = useState('')
  const [sending, setSending] = useState(false)
  const [error, setError] = useState('')
  const list = useRef<HTMLDivElement>(null)
  const started = useRef(false)

  const startNew = useCallback(async () => {
    try {
      const { id } = await createSession()
      store.set(id)
      setSession(id)
      setMessages([])
      setError('')
    } catch {
      setError('Cannot reach the server. Check that the backend is running, then reload the page.')
    }
  }, [])

  useEffect(() => {
    if (started.current) return // React runs effects twice in development
    started.current = true
    const saved = store.get()
    if (!saved) {
      void startNew()
      return
    }
    getMessages(saved)
      .then((old) => {
        setSession(saved)
        setMessages(old)
      })
      .catch(startNew) // the saved chat no longer exists on the server
  }, [startNew])

  useEffect(() => {
    list.current?.scrollTo({ top: list.current.scrollHeight })
  }, [messages, sending])

  async function send(text: string) {
    const query = text.trim()
    if (!query || session === null || sending) return
    setInput('')
    setError('')
    setSending(true)
    setMessages((m) => [...m, { role: 'user', content: query }])
    try {
      const { reply, escalated } = await sendMessage(session, query)
      setMessages((m) => [...m, { role: 'assistant', content: reply, escalated }])
    } catch (e) {
      setMessages((m) => m.slice(0, -1))
      setInput(query)
      setError(e instanceof ApiError ? e.message : 'Your message was not sent. Please try again.')
    } finally {
      setSending(false)
    }
  }

  function submit(e: FormEvent) {
    e.preventDefault()
    void send(input)
  }

  return (
    <section className="flex h-full flex-col overflow-hidden rounded-lg border border-stone-300 bg-white">
      <div ref={list} className="flex-1 space-y-3 overflow-y-auto p-4" aria-live="polite">
        {messages.length === 0 && (
          <div className="flex h-full flex-col items-center justify-center gap-4 text-center">
            <p className="text-stone-600">Ask about orders, delivery, refunds or your account.</p>
            <div className="flex flex-wrap justify-center gap-2">
              {EXAMPLES.map((q) => (
                <button
                  key={q}
                  onClick={() => void send(q)}
                  className="rounded-full border border-teal-700 px-3 py-1.5 text-sm text-teal-800 hover:bg-teal-50"
                >
                  {q}
                </button>
              ))}
            </div>
          </div>
        )}
        {messages.map((m, i) => (
          <Bubble key={i} message={m} />
        ))}
        {sending && <p className="text-sm text-stone-500">Typing…</p>}
      </div>

      {error && <p role="alert" className="border-t border-red-200 bg-red-50 px-4 py-2 text-sm text-red-800">{error}</p>}

      <form onSubmit={submit} className="flex gap-2 border-t border-stone-300 p-3">
        <label htmlFor="message" className="sr-only">Your message</label>
        <input
          id="message"
          value={input}
          maxLength={2000}
          onChange={(e) => setInput(e.target.value)}
          placeholder="Type your question"
          autoComplete="off"
          className="min-w-0 flex-1 rounded-md border border-stone-400 px-3 py-2 focus:border-teal-700 focus:outline-none focus:ring-1 focus:ring-teal-700"
        />
        <button
          disabled={sending || !input.trim()}
          className="rounded-md bg-teal-700 px-4 py-2 font-medium text-white hover:bg-teal-800 disabled:opacity-50"
        >
          Send
        </button>
        <button type="button" onClick={() => void startNew()} className="rounded-md px-2 text-sm text-stone-600 hover:bg-stone-100">
          New chat
        </button>
      </form>
    </section>
  )
}

function Bubble({ message }: { message: Message }) {
  const mine = message.role === 'user'
  const look = mine
    ? 'bg-teal-700 text-white'
    : message.escalated
      ? 'border border-amber-400 bg-amber-50 text-amber-950'
      : 'bg-stone-100'
  return (
    <div className={`flex ${mine ? 'justify-end' : 'justify-start'}`}>
      <div className={`max-w-[85%] whitespace-pre-wrap break-words rounded-lg px-3 py-2 ${look}`}>
        {message.escalated && <p className="mb-1 text-sm font-semibold">Marked for our team</p>}
        {message.content}
      </div>
    </div>
  )
}
