"""API and web page for the support bot."""

import json
import os
from contextlib import asynccontextmanager
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent
load_dotenv(ROOT / ".env")  # before the imports below, because they read it

from fastapi import FastAPI, HTTPException  # noqa: E402
from fastapi.middleware.cors import CORSMiddleware  # noqa: E402
from fastapi.responses import FileResponse  # noqa: E402

from .database import Base, SessionLocal, engine  # noqa: E402
from .models import FAQ  # noqa: E402
from .routes import chat, faqs  # noqa: E402
from .services import assistant  # noqa: E402

WEB = ROOT.parent / "frontend" / "dist"


def seed_sample_faqs() -> None:
    """Load the sample FAQs into an empty database, so the first run has something to answer."""
    with SessionLocal() as db:
        if db.query(FAQ).first() is None:
            rows = json.loads((ROOT / "sample_faqs.json").read_text(encoding="utf-8"))
            db.add_all(FAQ(**row) for row in rows)
            db.commit()


@asynccontextmanager
async def lifespan(_: FastAPI):
    Base.metadata.create_all(bind=engine)
    seed_sample_faqs()
    yield


app = FastAPI(title="AI Customer Support Bot", version="2.0.0", lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=os.getenv("CORS_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173").split(","),
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(chat.router, prefix="/api")
app.include_router(faqs.router, prefix="/api")


@app.get("/api/health", tags=["info"])
def health():
    return {"status": "ok", "mode": assistant.mode()}


@app.get("/{path:path}", include_in_schema=False)
def web(path: str):
    """Serve the built web page. Unknown paths get index.html, so /admin works after a refresh."""
    if path.startswith("api/"):
        raise HTTPException(404, "Not found")
    if not WEB.is_dir():
        return {"message": "API is running. Docs are at /docs. Build the frontend to see the web page here."}
    file = (WEB / path).resolve()
    if path and file.is_file() and file.is_relative_to(WEB.resolve()):
        return FileResponse(file)
    return FileResponse(WEB / "index.html")
