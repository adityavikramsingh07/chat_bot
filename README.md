# AI Customer Support Bot

A support chat that answers from your own FAQs. When it is not sure, it marks the question for a person instead of guessing.

![Tests](https://github.com/adityavikramsingh07/chat_bot/actions/workflows/tests.yml/badge.svg)

![The chat answering a refund question and marking an unknown question for the team](docs/chat.png)

## What it does

- Finds the right FAQ with BM25 search, written from scratch in 70 lines
- Uses Google Gemini to write a natural reply from those FAQs
- **Works without any API key:** it then replies with the best matching FAQ
- Falls back to the FAQ answer if Gemini is down, and never shows errors to customers
- Remembers the chat after a page refresh
- Has an admin page to add, upload (JSON or CSV) and delete FAQs

## Run it

You need Python 3.10+ and Node.js 20+.

```bash
git clone https://github.com/adityavikramsingh07/chat_bot.git
cd chat_bot

# build the web page
cd frontend && npm install && npm run build && cd ..

# start the app
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r backend/requirements.txt
uvicorn backend.main:app
```

Open http://127.0.0.1:8000. Seven sample FAQs are loaded on the first run.

Or with Docker:

```bash
docker build -t support-bot .
docker run -p 8000:8000 support-bot
```

## Settings

Copy `backend/.env.example` to `backend/.env`. Every setting is optional.

| Name | What it does |
|---|---|
| `GEMINI_API_KEY` | Turns on Gemini replies. Get a key at https://aistudio.google.com/apikey |
| `GEMINI_MODEL` | Default: `gemini-2.5-flash` |
| `ADMIN_TOKEN` | Password for changing FAQs. **Set this before you put the bot online** |
| `DB_URL` | Default: `sqlite:///./supportbot.db` |
| `CORS_ORIGINS` | Other websites allowed to call the API, separated by commas |

## How it works

```
question -> BM25 search over FAQs -> top 4 matches
                                        |
                    key set?  -- yes -> Gemini writes a reply from the matches
                        |                     |  not in the FAQs -> hand over to a person
                        no                    |  Gemini error    -> use the FAQ answer
                        |
                        +-> best FAQ, if at least half of the words match
                            otherwise hand over to a person
```

## API

Interactive docs are at `/docs`.

| Method | Path | What it does |
|---|---|---|
| POST | `/api/sessions` | Start a chat |
| GET | `/api/sessions/{id}/messages` | Read a chat |
| POST | `/api/chat` | Send a message |
| GET, POST | `/api/faqs` | List or add FAQs |
| POST | `/api/faqs/upload` | Upload a JSON or CSV file |
| DELETE | `/api/faqs/{id}` | Delete an FAQ |

## Work on it

```bash
uvicorn backend.main:app --reload     # terminal 1
cd frontend && npm run dev            # terminal 2, open http://localhost:5173
python -m pytest                      # 18 tests, no API key needed
```

## Limits

- Handing over only marks the message in the database. It does not send an email or open a ticket yet.
- Chat IDs are simple numbers with no login, so do not collect private details in the chat.

Built with FastAPI, SQLAlchemy, SQLite, Gemini, React, TypeScript and Tailwind CSS.
