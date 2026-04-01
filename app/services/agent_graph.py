from typing import TypedDict
from app.services.llm_service import classify_email, generate_reply
from app.services.rag_service import retrieve_context

class EmailState(TypedDict):
    subject: str
    body: str
    category: str
    priority: str
    sentiment: str
    kb_context: str
    ai_reply: str

def run_email_agent(subject: str, body: str):
    analysis = classify_email(subject, body)

    category = analysis.get("category", "general")
    priority = analysis.get("priority", "medium")
    sentiment = analysis.get("sentiment", "neutral")

    query = f"{category} {subject} {body}"
    kb_context = retrieve_context(query)

    ai_reply = generate_reply(subject, body, kb_context)

    return {
        "category": category,
        "priority": priority,
        "sentiment": sentiment,
        "kb_context": kb_context,
        "ai_reply": ai_reply,
        "status": "responded"
    }