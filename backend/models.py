from sqlalchemy import Column, Integer, String, Text, DateTime, Boolean, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime
from .database import Base


class Session(Base):
	__tablename__ = "sessions"
	id = Column(Integer, primary_key=True, index=True)
	created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
	messages = relationship("Message", back_populates="session", cascade="all, delete-orphan")


class Message(Base):
	__tablename__ = "messages"
	id = Column(Integer, primary_key=True, index=True)
	session_id = Column(Integer, ForeignKey("sessions.id"), nullable=False, index=True)
	role = Column(String(20), nullable=False)
	content = Column(Text, nullable=False)
	escalated = Column(Boolean, default=False, nullable=False)
	created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

	session = relationship("Session", back_populates="messages")


class FAQ(Base):
	__tablename__ = "faqs"
	id = Column(Integer, primary_key=True, index=True)
	question = Column(Text, nullable=False)
	answer = Column(Text, nullable=False)
	created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
