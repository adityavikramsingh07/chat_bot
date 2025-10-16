from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from typing import List
from sqlalchemy.orm import Session as OrmSession
from ..database import SessionLocal
from ..models import Session as ChatSession

router = APIRouter()


class SessionOut(BaseModel):
	id: int

	class Config:
		from_attributes = True


def get_db():
	db = SessionLocal()
	try:
		yield db
	finally:
		db.close()


@router.post("/sessions", response_model=SessionOut)
async def create_session(db: OrmSession = Depends(get_db)):
	session = ChatSession()
	db.add(session)
	db.commit()
	db.refresh(session)
	return session


@router.get("/sessions", response_model=List[SessionOut])
async def list_sessions(db: OrmSession = Depends(get_db)):
	items = db.query(ChatSession).order_by(ChatSession.created_at.desc()).all()
	return items
