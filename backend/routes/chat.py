from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session as OrmSession
from ..database import SessionLocal
from ..models import Session as ChatSession, Message
from ..utils.faq_retriever import retrieve_faq_context
from ..utils.gemini_client import generate_response, ESCALATION_PHRASE

router = APIRouter()


class ChatRequest(BaseModel):
	session_id: int
	query: str


class ChatResponse(BaseModel):
	reply: str
	escalated: bool


def get_db():
	db = SessionLocal()
	try:
		yield db
	finally:
		db.close()


@router.post("/chat", response_model=ChatResponse)
async def chat(req: ChatRequest, db: OrmSession = Depends(get_db)):
	session = db.query(ChatSession).filter(ChatSession.id == req.session_id).first()
	if not session:
		raise HTTPException(status_code=404, detail="Session not found")

	# Save user message
	user_msg = Message(session_id=session.id, role="user", content=req.query)
	db.add(user_msg)
	db.commit()
	db.refresh(user_msg)

	# Build history
	history = [
		{"role": m.role, "content": m.content}
		for m in db.query(Message).filter(Message.session_id == session.id).order_by(Message.created_at.asc()).all()
	]

	# Retrieve FAQ context
	context = retrieve_faq_context(db, req.query)

	# LLM response
	reply = generate_response(context=context, user_query=req.query, history=history)
	escalated = ESCALATION_PHRASE in reply

	# Save assistant message
	assistant_msg = Message(
		session_id=session.id,
		role="assistant",
		content=reply,
		escalated=escalated,
	)
	db.add(assistant_msg)
	db.commit()

	return ChatResponse(reply=reply, escalated=escalated)
