import React from 'react'
import Header from './components/Header'

type Props = { children: React.ReactNode }

export default function App({ children }: Props) {
	return (
		<div className="min-h-screen bg-gray-50 text-gray-900">
			<Header />
			<main className="max-w-4xl mx-auto p-4">
				{children}
			</main>
		</div>
	)
}
