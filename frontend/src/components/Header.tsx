import React from 'react'
import { Link, useLocation } from 'react-router-dom'

export default function Header() {
	const { pathname } = useLocation()
	return (
		<header className="bg-white border-b">
			<div className="max-w-4xl mx-auto px-4 py-3 flex items-center justify-between">
				<Link to="/" className="font-semibold text-lg">AI Customer Support Bot</Link>
				<nav className="flex items-center gap-3">
					<Link to="/" className={`text-sm ${pathname==='/'?'text-blue-600 font-medium':'text-gray-600'}`}>Chat</Link>
					<Link to="/admin" className={`text-sm ${pathname==='/admin'?'text-blue-600 font-medium':'text-gray-600'}`}>Admin</Link>
				</nav>
			</div>
		</header>
	)
}
