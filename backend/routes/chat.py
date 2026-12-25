from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session as Db

from ..database import get_db
from ..models import FAQ, Message
from ..models import Session as ChatSession
from ..services import assistant, retriever

router = APIRouter(tags=["chat"])


class SessionOut(BaseModel):
    id: int


class ChatIn(BaseModel):
    session_id: int
    query: str = Field(min_length=1, max_length=2000)


class ChatOut(BaseModel):
    reply: str
    escalated: bool


class MessageOut(BaseModel):
    role: str
    content: str
    escalated: bool

    model_config = {"from_attributes": True}


def _session(session_id: int, db: Db) -> ChatSession:
    session = db.get(ChatSession, session_id)
    if session is None:
        raise HTTPException(404, "Session not found")
    return session


@router.post("/sessions", response_model=SessionOut, status_code=201)
def create_session(db: Db = Depends(get_db)):
    session = ChatSession()
    db.add(session)
    db.commit()
    return SessionOut(id=session.id)


@router.get("/sessions/{session_id}/messages", response_model=list[MessageOut])
def list_messages(session_id: int, db: Db = Depends(get_db)):
    session = _session(session_id, db)
    return sorted(session.messages, key=lambda m: m.id)


@router.post("/chat", response_model=ChatOut)
def chat(req: ChatIn, db: Db = Depends(get_db)):
    session = _session(req.session_id, db)
    history = [{"role": m.role, "content": m.content} for m in sorted(session.messages, key=lambda m: m.id)]
    reply = assistant.answer(req.query, retriever.search(db.query(FAQ).all(), req.query), history)

    db.add(Message(session_id=session.id, role="user", content=req.query))
    db.flush()  # gives the question a lower id than the reply
    db.add(Message(session_id=session.id, role="assistant", content=reply.text, escalated=reply.escalated))
    db.commit()
    return ChatOut(reply=reply.text, escalated=reply.escalated)
