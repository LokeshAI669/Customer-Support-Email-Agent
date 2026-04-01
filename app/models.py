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

    # Industry-style workflow fields
    status = Column(String, default="New")  # New, Triaged, Drafted, Needs Review, Approved, Sent, Escalated, Closed
    confidence = Column(Integer, default=75)
    escalation = Column(String, default="No")
    sla = Column(String, default="24h")

    ai_reply = Column(Text, default="")
    suggested_replies = Column(Text, default="")
    suggested_actions = Column(Text, default="")
    kb_context = Column(Text, default="")
    timeline = Column(Text, default="")

    created_at = Column(DateTime, default=datetime.utcnow)