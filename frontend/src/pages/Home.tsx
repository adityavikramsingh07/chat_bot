import React from 'react'
import ChatBox from '../components/ChatBox'

export default function Home() {
	return (
		<div className="space-y-4">
			<h1 className="text-xl font-semibold">Chat</h1>
			<ChatBox />
		</div>
	)
}
