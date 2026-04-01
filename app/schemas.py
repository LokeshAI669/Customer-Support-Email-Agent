from pydantic import BaseModel
from datetime import datetime

class EmailCreate(BaseModel):
    sender: str
    subject: str
    body: str

class EmailResponse(BaseModel):
    id: int
    sender: str
    subject: str
    body: str
    category: str
    priority: str
    sentiment: str
    status: str
    confidence: int
    escalation: str
    sla: str
    ai_reply: str
    suggested_replies: str
    suggested_actions: str
    kb_context: str
    timeline: str
    created_at: datetime

    class Config:
        from_attributes = True