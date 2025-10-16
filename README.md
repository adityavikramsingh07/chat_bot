# AI Customer Support Bot (Gemini + FastAPI + SQLite + React)

A full-stack AI-powered customer support chatbot. It answers FAQs, maintains conversational context, and escalates to a human when unsure.

## Tech Stack
- Backend: FastAPI (Python), SQLite (SQLAlchemy)
- LLM: Google Gemini (google-genai client), default model: gemini-2.5-flash
- Frontend: React + Tailwind CSS (Vite + TypeScript)

## System Prompt & Style
The bot is configured to behave like a friendly human support agent (persona: “Ava”).

Prompt highlights:
- Be warm, empathetic, and concise
- Use FAQ context and chat history for accurate answers
- Provide 2–5 bullet points or 1–2 short paragraphs
- Offer a helpful follow-up question to confirm resolution
- Only escalate when truly necessary, using: "I'm forwarding this to our human support team."

Greeting handling:
- Simple greetings ("hi", "hello") get a friendly human-like response.

FAQ retrieval:
- Lightweight keyword scoring returns the most relevant FAQs for context.

## Folder Structure
```
ai-customer-support-bot/
├── backend/
│   ├── main.py
│   ├── database.py
│   ├── models.py
│   ├── routes/
│   │   ├── chat.py
│   │   ├── faqs.py
│   │   └── sessions.py
│   ├── utils/
│   │   ├── gemini_client.py
│   │   └── faq_retriever.py
│   ├── requirements.txt
│   └── .env (create)
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── ChatBox.tsx
│   │   │   ├── MessageBubble.tsx
│   │   │   ├── FileUploader.tsx
│   │   │   └── Header.tsx
│   │   ├── pages/
│   │   │   ├── Home.tsx
│   │   │   └── Admin.tsx
│   │   ├── api/
│   │   │   ├── chatApi.ts
│   │   │   └── faqApi.ts
│   │   └── App.tsx
│   ├── package.json
│   ├── tailwind.config.js
│   └── tsconfig.json
└── README.md
```

## Prerequisites
- Python 3.10+
- Node.js 18+
- A Google Gemini API key (`GEMINI_API_KEY`)

## Backend Setup
```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt

# Create .env (same folder as backend/main.py)
# .env
# GEMINI_API_KEY=<your_google_generative_ai_key>
# DB_URL=sqlite:///./supportbot.db

# Start from project root (ensures package imports work)
cd ..
python -m uvicorn backend.main:app --reload
```
- API: http://127.0.0.1:8000
- Docs: http://127.0.0.1:8000/docs

## Frontend Setup
```powershell
cd frontend
npm install
# Optionally override API base:
# $env:VITE_API_BASE="http://127.0.0.1:8000/api"
npm run dev
```
- Open: http://127.0.0.1:5173

## Sample Data
- Upload `backend/sample_faqs.json` on the Admin page or via API to seed FAQs.

## API Examples (PowerShell)
```powershell
# Create session
$session = Invoke-RestMethod -Method Post -Uri "http://127.0.0.1:8000/api/sessions"

# Chat
Invoke-RestMethod -Method Post -Uri "http://127.0.0.1:8000/api/chat" `
 -Body (@{ session_id = $session.id; query = "Say 'pong' only." } | ConvertTo-Json) `
 -ContentType "application/json"

# Upload FAQs (JSON)
Invoke-RestMethod -Method Post -Uri "http://127.0.0.1:8000/api/faqs/upload" `
 -InFile "..\backend\sample_faqs.json" `
 -ContentType "application/json"
```

## Troubleshooting
- Uvicorn not found: use `python -m uvicorn backend.main:app --reload`
- Relative import error: run from project root (not inside backend)
- `GEMINI_API_KEY` not detected:
  - Ensure `backend/.env` exists and restart the server
  - Or set in shell: `$env:GEMINI_API_KEY = "<key>"`
- Model errors (NotFound/Safety):
  - List available models:
    ```powershell
    python -c "from google import genai;import os;c=genai.Client(api_key=os.getenv('GEMINI_API_KEY'));print([m.name for m in c.models.list()])"
    ```
  - Set `MODEL_NAME` in `backend/utils/gemini_client.py` to one in your list
- Frontend 404/CORS:
  - API base defaults to `http://127.0.0.1:8000/api` (override via `VITE_API_BASE`)
  - Backend CORS allows all origins

## Demo
- Placeholder: [Add your demo video link here]

## License
MIT
