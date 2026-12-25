import { useEffect, useState } from 'react'
import type { ChangeEvent, FormEvent } from 'react'
import { ApiError, createFaq, deleteFaq, listFaqs, setAdminToken, uploadFaqs } from '../api'
import type { Faq } from '../api'

const field =
  'w-full rounded-md border border-stone-400 bg-white px-3 py-2 focus:border-teal-700 focus:outline-none focus:ring-1 focus:ring-teal-700'

export default function Admin() {
  const [faqs, setFaqs] = useState<Faq[]>([])
  const [question, setQuestion] = useState('')
  const [answer, setAnswer] = useState('')
  const [notice, setNotice] = useState<{ text: string; bad?: boolean }>()
  const [needsToken, setNeedsToken] = useState(false)

  const refresh = () => listFaqs().then(setFaqs)

  useEffect(() => {
    refresh().catch(() => setNotice({ text: 'Cannot reach the server.', bad: true }))
  }, [])

  async function run(action: () => Promise<string>) {
    try {
      const text = await action()
      await refresh()
      setNotice({ text })
    } catch (e) {
      if (e instanceof ApiError && e.status === 401) setNeedsToken(true)
      setNotice({ text: e instanceof ApiError ? e.message : 'Something went wrong. Please try again.', bad: true })
    }
  }

  function add(e: FormEvent) {
    e.preventDefault()
    void run(async () => {
      await createFaq({ question: question.trim(), answer: answer.trim() })
      setQuestion('')
      setAnswer('')
      return 'FAQ added.'
    })
  }

  function upload(e: ChangeEvent<HTMLInputElement>) {
    const file = e.target.files?.[0]
    e.target.value = ''
    if (file) void run(async () => `${(await uploadFaqs(file)).added} FAQs added.`)
  }

  return (
    <div className="h-full space-y-6 overflow-y-auto pb-4">
      {notice && (
        <p role="status" className={`rounded-md px-3 py-2 text-sm ${notice.bad ? 'bg-red-50 text-red-800' : 'bg-teal-50 text-teal-900'}`}>
          {notice.text}
        </p>
      )}
      {needsToken && (
        <label className="block text-sm font-medium">
          Admin token
          <input type="password" className={`${field} mt-1`} onChange={(e) => setAdminToken(e.target.value)} />
        </label>
      )}

      <form onSubmit={add} className="space-y-3">
        <h1 className="text-lg font-semibold">Add an FAQ</h1>
        <label className="block text-sm font-medium">
          Question
          <input required maxLength={500} className={`${field} mt-1 font-normal`} value={question} onChange={(e) => setQuestion(e.target.value)} />
        </label>
        <label className="block text-sm font-medium">
          Answer
          <textarea required maxLength={4000} rows={3} className={`${field} mt-1 font-normal`} value={answer} onChange={(e) => setAnswer(e.target.value)} />
        </label>
        <div className="flex flex-wrap items-center gap-3">
          <button className="rounded-md bg-teal-700 px-4 py-2 font-medium text-white hover:bg-teal-800">Add FAQ</button>
          <label className="cursor-pointer rounded-md border border-stone-400 px-4 py-2 hover:bg-white focus-within:ring-2 focus-within:ring-teal-700">
            Upload JSON or CSV
            <input type="file" accept=".json,.csv" className="sr-only" onChange={upload} />
          </label>
        </div>
      </form>

      <section>
        <h2 className="mb-2 text-lg font-semibold">All FAQs ({faqs.length})</h2>
        <ul className="divide-y divide-stone-200 rounded-lg border border-stone-300 bg-white">
          {faqs.map((f) => (
            <li key={f.id} className="flex items-start justify-between gap-4 p-4">
              <div className="min-w-0 break-words">
                <p className="font-medium">{f.question}</p>
                <p className="text-stone-600">{f.answer}</p>
              </div>
              <button
                onClick={() => void run(async () => (await deleteFaq(f.id), 'FAQ deleted.'))}
                aria-label={`Delete: ${f.question}`}
                className="shrink-0 rounded-md px-2 py-1 text-sm text-red-700 hover:bg-red-50"
              >
                Delete
              </button>
            </li>
          ))}
          {faqs.length === 0 && <li className="p-4 text-stone-600">No FAQs yet. The bot sends every question to a person until you add some.</li>}
        </ul>
      </section>
    </div>
  )
}
