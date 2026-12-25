import type { ReactNode } from 'react'
import { NavLink } from 'react-router-dom'

const link = ({ isActive }: { isActive: boolean }) =>
  `rounded-md px-3 py-1.5 text-sm ${isActive ? 'bg-teal-800 text-white' : 'text-teal-50 hover:bg-teal-800/60'}`

export default function App({ children }: { children: ReactNode }) {
  return (
    <div className="flex h-dvh flex-col bg-stone-100 text-stone-900">
      <header className="bg-teal-700">
        <div className="mx-auto flex max-w-3xl items-center justify-between px-4 py-3">
          <span className="font-semibold text-white">Support bot</span>
          <nav className="flex gap-1">
            <NavLink to="/" end className={link}>Chat</NavLink>
            <NavLink to="/admin" className={link}>Edit FAQs</NavLink>
          </nav>
        </div>
      </header>
      <main className="mx-auto min-h-0 w-full max-w-3xl flex-1 p-4">{children}</main>
    </div>
  )
}
