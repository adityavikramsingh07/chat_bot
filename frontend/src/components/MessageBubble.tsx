import React from 'react'

export type Message = {
	id?: number
	role: 'user' | 'assistant'
	content: string
	escalated?: boolean
}

export default function MessageBubble({ message }: { message: Message }) {
	const isUser = message.role === 'user'
	return (
		<div className={`flex ${isUser ? 'justify-end' : 'justify-start'} my-2`}>
			<div className={`max-w-[80%] rounded-lg px-3 py-2 text-sm whitespace-pre-wrap ${
				isUser ? 'bg-blue-600 text-white' : message.escalated ? 'bg-red-50 text-red-700 border border-red-200' : 'bg-gray-100'
			}`}>
				{message.content}
			</div>
		</div>
	)
}
