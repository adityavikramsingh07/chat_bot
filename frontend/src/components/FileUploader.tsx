import React, { useRef, useState } from 'react'
import { uploadFaqs } from '../api/faqApi'

export default function FileUploader() {
	const inputRef = useRef<HTMLInputElement | null>(null)
	const [status, setStatus] = useState<string>('')

	async function onUpload(e: React.ChangeEvent<HTMLInputElement>) {
		const file = e.target.files?.[0]
		if (!file) return
		setStatus('Uploading...')
		try {
			await uploadFaqs(file)
			setStatus('Uploaded successfully')
			if (inputRef.current) inputRef.current.value = ''
		} catch (e) {
			setStatus('Upload failed')
		}
	}

	return (
		<div>
			<input ref={inputRef} type="file" accept=".json,.csv" onChange={onUpload} className="block" />
			{status && <p className="text-sm text-gray-600 mt-1">{status}</p>}
		</div>
	)
}
