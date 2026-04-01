import os
from dotenv import load_dotenv
from google import genai

from app import crud, schemas

load_dotenv()

client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))


def fallback_logic(email: schemas.EmailCreate):
    text = (email.subject + " " + email.body).lower()

    category = "General Inquiry"
    priority = "Low"
    sentiment = "Neutral"
    confidence = 75
    escalation = "No"
    sla = "24h"

    kb_context = "General support inquiries are answered within 24 hours."
    ai_reply = (
        "Hi,\n\n"
        "Thank you for contacting us. We’ve received your message and our team will respond soon.\n\n"
        "Best regards,\nSupport Team"
    )

    suggested_replies = (
        "1. Thank you for contacting support.\n"
        "2. We have received your request.\n"
        "3. Our team will get back to you shortly."
    )

    suggested_actions = (
        "1. Review the customer's issue.\n"
        "2. Check internal documentation.\n"
        "3. Respond within SLA."
    )

    status = "Triaged"

    if "refund" in text or "charged" in text or "billing" in text:
        category = "Billing"
        priority = "High"
        sentiment = "Negative"
        confidence = 93
        escalation = "Yes"
        sla = "4h"
        kb_context = "Refunds are available for duplicate charges. Ask for billing date and transaction ID."

    elif "login" in text or "password" in text:
        category = "Account Access"
        priority = "Medium"
        confidence = 88
        escalation = "No"
        sla = "8h"
        kb_context = "Users can reset passwords using the Forgot Password option."

    elif "bug" in text or "error" in text or "issue" in text:
        category = "Technical Support"
        priority = "Medium"
        sentiment = "Negative"
        confidence = 86
        escalation = "Yes"
        sla = "12h"
        kb_context = "Technical issues should be logged and investigated by the engineering team."

    timeline = (
        "1. Email Received\n"
        "2. Ticket Created\n"
        "3. Category Classified\n"
        "4. Priority Assigned\n"
        "5. Sentiment Tagged\n"
        "6. SLA Assigned\n"
        "7. Escalation Evaluated\n"
        "8. Suggested Actions Generated\n"
        "9. Reply Draft Generated\n"
        "10. Marked Triaged"
    )

    return {
        "sender": email.sender,
        "subject": email.subject,
        "body": email.body,
        "category": category,
        "priority": priority,
        "sentiment": sentiment,
        "status": status,
        "confidence": confidence,
        "escalation": escalation,
        "sla": sla,
        "ai_reply": ai_reply,
        "suggested_replies": suggested_replies,
        "suggested_actions": suggested_actions,
        "kb_context": kb_context,
        "timeline": timeline
    }


def process_email(db, email: schemas.EmailCreate):
    try:
        prompt = f"""
You are a professional customer support agent.

Read this customer email and write a professional helpful support reply.

Customer Email:
Subject: {email.subject}
Body: {email.body}
"""

        response = client.models.generate_content(
            model="gemini-1.5-flash",
            contents=prompt
        )

        ai_reply = response.text

        data = fallback_logic(email)
        data["ai_reply"] = ai_reply
        data["timeline"] += "\n11. AI Reply Generated using Gemini"

    except Exception as e:
        data = fallback_logic(email)
        data["timeline"] += f"\n11. Gemini fallback used ({str(e)[:80]})"

    return crud.create_email(db, data)