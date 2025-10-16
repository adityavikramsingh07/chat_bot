from fastapi import APIRouter, Depends, UploadFile, File, HTTPException
from pydantic import BaseModel
from typing import List
from sqlalchemy.orm import Session as OrmSession
import json
import csv
from ..database import SessionLocal
from ..models import FAQ

router = APIRouter()


class FAQIn(BaseModel):
	question: str
	answer: str


class FAQOut(BaseModel):
	id: int
	question: str
	answer: str

	class Config:
		from_attributes = True


def get_db():
	db = SessionLocal()
	try:
		yield db
	finally:
		db.close()


@router.get("/faqs", response_model=List[FAQOut])
async def list_faqs(db: OrmSession = Depends(get_db)):
	items = db.query(FAQ).order_by(FAQ.created_at.desc()).all()
	return items


@router.post("/faqs", response_model=FAQOut)
async def create_faq(faq: FAQIn, db: OrmSession = Depends(get_db)):
	item = FAQ(question=faq.question, answer=faq.answer)
	db.add(item)
	db.commit()
	db.refresh(item)
	return item


@router.delete("/faqs/{faq_id}")
async def delete_faq(faq_id: int, db: OrmSession = Depends(get_db)):
	item = db.query(FAQ).filter(FAQ.id == faq_id).first()
	if not item:
		raise HTTPException(status_code=404, detail="FAQ not found")
	db.delete(item)
	db.commit()
	return {"deleted": True}


@router.post("/faqs/upload")
async def upload_faqs(file: UploadFile = File(...), db: OrmSession = Depends(get_db)):
	filename = file.filename or ""
	content = await file.read()
	created = 0
	try:
		if filename.lower().endswith(".json"):
			data = json.loads(content.decode("utf-8"))
			for item in data:
				q = item.get("question")
				a = item.get("answer")
				if q and a:
					db.add(FAQ(question=q, answer=a))
		elif filename.lower().endswith(".csv"):
			reader = csv.DictReader(content.decode("utf-8").splitlines())
			for row in reader:
				q = row.get("question")
				a = row.get("answer")
				if q and a:
					db.add(FAQ(question=q, answer=a))
		else:
			raise HTTPException(status_code=400, detail="Unsupported file type. Use JSON or CSV.")
		db.commit()
		created = db.query(FAQ).count()
	except json.JSONDecodeError:
		raise HTTPException(status_code=400, detail="Invalid JSON format.")
	return {"ok": True, "total_faqs": created}
