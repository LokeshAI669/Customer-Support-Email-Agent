from sqlalchemy import Column, Integer, String, Text, DateTime
from datetime import datetime
from app.database import Base

class Email(Base):
    __tablename__ = "emails"

    id = Column(Integer, primary_key=True, index=True)
    sender = Column(String, nullable=False)
    subject = Column(String, nullable=False)
    body = Column(Text, nullable=False)

    category = Column(String, default="General Inquiry")
    priority = Column(String, default="Low")
    sentiment = Column(String, default="Neutral")
    status = Column(String, default="Pending")

    confidence = Column(Integer, default=75)

    ai_reply = Column(Text, default="")
    suggested_replies = Column(Text, default="")
    kb_context = Column(Text, default="")
    timeline = Column(Text, default="")

    created_at = Column(DateTime, default=datetime.utcnow)
    