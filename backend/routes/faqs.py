import csv
import io
import json
import os
import secrets

from fastapi import APIRouter, Depends, File, Header, HTTPException, UploadFile
from pydantic import BaseModel, Field, TypeAdapter, ValidationError
from sqlalchemy.orm import Session as Db

from ..database import get_db
from ..models import FAQ

router = APIRouter(prefix="/faqs", tags=["faqs"])
MAX_UPLOAD_BYTES = 1_000_000


def require_admin(x_admin_token: str = Header(default="")):
    """Only checked when ADMIN_TOKEN is set. Set it before putting the bot online."""
    expected = os.getenv("ADMIN_TOKEN")
    if expected and not secrets.compare_digest(x_admin_token.encode(), expected.encode()):
        raise HTTPException(401, "Admin token is missing or wrong")


class FAQIn(BaseModel):
    question: str = Field(min_length=1, max_length=500)
    answer: str = Field(min_length=1, max_length=4000)


class FAQOut(FAQIn):
    id: int

    model_config = {"from_attributes": True}


@router.get("", response_model=list[FAQOut])
def list_faqs(db: Db = Depends(get_db)):
    return db.query(FAQ).order_by(FAQ.id.desc()).all()


@router.post("", response_model=FAQOut, status_code=201, dependencies=[Depends(require_admin)])
def create_faq(faq: FAQIn, db: Db = Depends(get_db)):
    item = FAQ(**faq.model_dump())
    db.add(item)
    db.commit()
    return item


@router.delete("/{faq_id}", status_code=204, dependencies=[Depends(require_admin)])
def delete_faq(faq_id: int, db: Db = Depends(get_db)):
    item = db.get(FAQ, faq_id)
    if item is None:
        raise HTTPException(404, "FAQ not found")
    db.delete(item)
    db.commit()


@router.post("/upload", dependencies=[Depends(require_admin)])
def upload_faqs(file: UploadFile = File(...), db: Db = Depends(get_db)):
    raw = file.file.read(MAX_UPLOAD_BYTES + 1)
    if len(raw) > MAX_UPLOAD_BYTES:
        raise HTTPException(413, "File is larger than 1 MB")
    name = (file.filename or "").lower()
    try:
        text = raw.decode("utf-8-sig")
        if name.endswith(".json"):
            rows = json.loads(text)
        elif name.endswith(".csv"):
            rows = list(csv.DictReader(io.StringIO(text)))
        else:
            raise HTTPException(415, "Upload a .json or .csv file")
        items = TypeAdapter(list[FAQIn]).validate_python(rows)
    except (UnicodeDecodeError, json.JSONDecodeError, ValidationError):
        raise HTTPException(422, "Each row needs a question and an answer") from None

    # All rows or none: a bad row must not leave half a file behind.
    db.add_all(FAQ(**i.model_dump()) for i in items)
    db.commit()
    return {"added": len(items)}
