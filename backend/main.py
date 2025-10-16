from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
from pathlib import Path

# Load environment variables from backend/.env before importing local modules
load_dotenv(dotenv_path=Path(__file__).parent / ".env")

from .database import engine, Base
from .routes import chat as chat_routes
from .routes import faqs as faq_routes
from .routes import sessions as session_routes

# Create DB tables on startup
Base.metadata.create_all(bind=engine)

app = FastAPI(title="AI Customer Support Bot", version="1.0.0")

# CORS (adjust origins as needed)
app.add_middleware(
	CORSMiddleware,
	allow_origins=["*"],
	allow_credentials=True,
	allow_methods=["*"],
	allow_headers=["*"],
)

# Include routers
app.include_router(chat_routes.router, prefix="/api", tags=["chat"]) 
app.include_router(faq_routes.router, prefix="/api", tags=["faqs"]) 
app.include_router(session_routes.router, prefix="/api", tags=["sessions"]) 


@app.get("/")
async def root():
	return {"message": "AI Customer Support Bot API"}
