import anthropic
import json
import os
from dotenv import load_dotenv
from sqlalchemy.orm import Session
from app import schemas
from app.models import Email

load_dotenv()

client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))


# ---------------- RULE-BASED HELPERS ---------------- #

def detect_category(subject: str, body: str) -> str:
    text = f"{subject} {body}".lower()

    bug_keywords = [
        "bug", "glitch", "broken", "unexpected behavior",
        "button not working", "app crashes", "screen freezes",
        "not responding", "crash", "freezing", "stuck"
    ]

    technical_keywords = [
        "error", "issue", "not working", "unable", "failed", "failure",
        "login problem", "server error", "internal server error",
        "page not loading", "dashboard not opening", "api error",
        "system issue", "technical issue", "problem in app",
        "loading problem", "email not sending", "analytics not opening",
        "500 error", "404 error", "cannot login", "website down",
        "app not opening", "system not working"
    ]

    billing_keywords = [
        "refund", "payment", "charged", "invoice", "billing",
        "subscription", "money", "double charged", "plan amount",
        "deducted", "transaction", "amount", "price", "pricing"
    ]

    feature_keywords = [
        "feature request", "please add", "can you add", "new feature",
        "i want option", "dark mode", "export option", "improvement",
        "enhancement", "add support for", "need feature"
    ]

    if any(word in text for word in bug_keywords):
        return "Bug Report"
    elif any(word in text for word in technical_keywords):
        return "Technical Issue"
    elif any(word in text for word in billing_keywords):
        return "Billing"
    elif any(word in text for word in feature_keywords):
        return "Feature Request"
    else:
        return "General Inquiry"


def detect_priority(subject: str, body: str, category: str) -> str:
    text = f"{subject} {body}".lower()

    critical_keywords = [
        "urgent", "asap", "immediately", "critical", "production down",
        "system down", "cannot access", "payment failed for all users",
        "server down", "major outage"
    ]

    high_keywords = [
        "not working", "error", "failed", "unable", "problem",
        "technical issue", "bug", "crash", "refund", "charged wrongly"
    ]

    medium_keywords = [
        "slow", "delay", "question", "clarification", "need help"
    ]

    if any(word in text for word in critical_keywords):
        return "Critical"
    elif any(word in text for word in high_keywords):
        return "High"
    elif any(word in text for word in medium_keywords):
        return "Medium"
    elif category in ["Technical Issue", "Bug Report"]:
        return "High"
    else:
        return "Low"


def detect_sentiment(subject: str, body: str) -> str:
    text = f"{subject} {body}".lower()

    frustrated_keywords = [
        "very disappointed", "frustrated", "angry", "worst",
        "ridiculous", "fed up", "unacceptable", "terrible",
        "again and again", "still not working"
    ]

    negative_keywords = [
        "problem", "issue", "error", "failed", "not working",
        "bad", "unable", "wrong", "difficult"
    ]

    positive_keywords = [
        "thank you", "great", "good", "appreciate", "awesome", "nice"
    ]

    if any(word in text for word in frustrated_keywords):
        return "Frustrated"
    elif any(word in text for word in negative_keywords):
        return "Negative"
    elif any(word in text for word in positive_keywords):
        return "Positive"
    else:
        return "Neutral"


def decide_escalation(priority: str, sentiment: str) -> str:
    if priority == "Critical" or sentiment == "Frustrated":
        return "Yes"
    return "No"


def decide_sla(category: str, priority: str) -> str:
    if category == "Billing":
        return "4h"
    if priority == "Critical":
        return "4h"
    if priority == "High":
        return "8h"
    if priority == "Medium":
        return "24h"
    return "48h"


def validate_analysis(analysis: dict, subject: str, body: str) -> dict:
    allowed_categories = ["Technical Issue", "Billing", "General Inquiry", "Feature Request", "Bug Report"]
    allowed_priorities = ["Low", "Medium", "High", "Critical"]
    allowed_sentiments = ["Positive", "Neutral", "Negative", "Frustrated"]
    allowed_escalation = ["Yes", "No"]
    allowed_sla = ["4h", "8h", "24h", "48h"]

    rule_category = detect_category(subject, body)
    rule_priority = detect_priority(subject, body, rule_category)
    rule_sentiment = detect_sentiment(subject, body)
    rule_escalation = decide_escalation(rule_priority, rule_sentiment)
    rule_sla = decide_sla(rule_category, rule_priority)

    ai_category = analysis.get("category", "General Inquiry")
    ai_priority = analysis.get("priority", "Low")
    ai_sentiment = analysis.get("sentiment", "Neutral")
    ai_escalation = analysis.get("escalation", "No")
    ai_sla = analysis.get("sla", "24h")
    ai_confidence = analysis.get("confidence", 75)

    # Prefer rule-based if it's more specific than General Inquiry
    final_category = rule_category if rule_category != "General Inquiry" else ai_category
    if final_category not in allowed_categories:
        final_category = "General Inquiry"

    # Priority
    final_priority = rule_priority if final_category in ["Technical Issue", "Bug Report", "Billing"] else ai_priority
    if final_priority not in allowed_priorities:
        final_priority = "Low"

    # Sentiment
    final_sentiment = rule_sentiment if rule_sentiment != "Neutral" else ai_sentiment
    if final_sentiment not in allowed_sentiments:
        final_sentiment = "Neutral"

    # Escalation
    final_escalation = decide_escalation(final_priority, final_sentiment)
    if final_escalation not in allowed_escalation:
        final_escalation = "No"

    # SLA
    final_sla = decide_sla(final_category, final_priority)
    if final_sla not in allowed_sla:
        final_sla = "24h"

    # Confidence
    try:
        final_confidence = int(ai_confidence)
    except:
        final_confidence = 75

    if final_confidence < 0 or final_confidence > 100:
        final_confidence = 75

    analysis["category"] = final_category
    analysis["priority"] = final_priority
    analysis["sentiment"] = final_sentiment
    analysis["escalation"] = final_escalation
    analysis["sla"] = final_sla
    analysis["confidence"] = final_confidence

    return analysis


# ---------------- AI ANALYSIS ---------------- #

def analyze_email(subject: str, body: str, sender: str) -> dict:
    response = client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=1000,
        messages=[{
            "role": "user",
            "content": f"""You are an expert customer support agent.
Analyze this customer support email and return ONLY valid JSON, nothing else.
No extra text, no markdown, no code blocks. Just the JSON object.

{{
  "category": "General Inquiry",
  "priority": "Low",
  "sentiment": "Neutral",
  "escalation": "No",
  "sla": "24h",
  "confidence": 85,
  "ai_reply": "Dear Customer,\\n\\nThank you for contacting us...\\n\\nBest regards,\\nSupport Team",
  "suggested_replies": "1. Thank you for contacting support.\\n2. We have received your request.\\n3. Our team will get back to you shortly.",
  "suggested_actions": "1. Review the customer issue.\\n2. Check internal documentation.\\n3. Respond within SLA.",
  "kb_context": "General support inquiries are answered within 24 hours."
}}

STRICT RULES - follow exactly:
- category must be ONE of: Technical Issue, Billing, General Inquiry, Feature Request, Bug Report
- priority must be ONE of: Low, Medium, High, Critical
- sentiment must be ONE of: Positive, Neutral, Negative, Frustrated
- escalation must be exactly: Yes or No
- sla must be ONE of: 4h, 8h, 24h, 48h
- confidence must be integer between 0 and 100
- If priority is Critical → escalation MUST be Yes
- If sentiment is Frustrated → escalation MUST be Yes
- If category is Billing → sla MUST be 4h
- If email mentions error, crash, bug, failed login, server issue, internal server error, dashboard not opening, page not loading → category should likely be Technical Issue or Bug Report
- ai_reply MUST be personalized to this specific customer email
- ai_reply MUST be professional, empathetic and helpful
- Return ONLY the JSON object, absolutely nothing else

Sender: {sender}
Subject: {subject}
Body: {body}"""
        }]
    )

    text = response.content[0].text.strip()

    # Clean up if Claude returns markdown code blocks
    if "```" in text:
        text = text.split("```")[1]
        if text.startswith("json"):
            text = text[4:]
        text = text.strip()

    # Clean up any leading/trailing characters
    start = text.find("{")
    end = text.rfind("}") + 1
    if start != -1 and end != 0:
        text = text[start:end]

    return json.loads(text)


# ---------------- MAIN PROCESS FUNCTION ---------------- #

def process_email(db: Session, email_data: schemas.EmailCreate):
    """Process email - called from emails.py as process_email(db, email_data)"""

    timeline_steps = [
        "1. Email Received",
        "2. Ticket Created",
        "3. Category Classified",
        "4. Priority Assigned",
        "5. Sentiment Tagged",
        "6. SLA Assigned",
        "7. Escalation Evaluated",
        "8. Suggested Actions Generated",
        "9. Reply Draft Generated",
        "10. Marked Triaged"
    ]

    try:
        analysis = analyze_email(
            subject=email_data.subject,
            body=email_data.body,
            sender=email_data.sender
        )
    except Exception as e:
        print(f"Claude API Error: {e}")
        analysis = {
            "category": "General Inquiry",
            "priority": "Low",
            "sentiment": "Neutral",
            "escalation": "No",
            "sla": "24h",
            "confidence": 75,
            "ai_reply": (
                f"Dear Customer,\n\n"
                f"Thank you for reaching out to us regarding '{email_data.subject}'.\n"
                f"We have received your message and our support team will "
                f"review it shortly.\n\n"
                f"We aim to respond within 24 hours.\n\n"
                f"Best regards,\nSupport Team"
            ),
            "suggested_replies": (
                "1. Thank you for contacting support.\n"
                "2. We have received your request.\n"
                "3. Our team will get back to you shortly."
            ),
            "suggested_actions": (
                "1. Review the customer's issue carefully.\n"
                "2. Check internal documentation for solutions.\n"
                "3. Respond within SLA timeframe."
            ),
            "kb_context": "General support inquiries are answered within 24 hours."
        }
        timeline_steps.append(f"11. Fallback used due to error: {str(e)[:80]}")

    # Apply validation + smart rule corrections
    analysis = validate_analysis(
        analysis=analysis,
        subject=email_data.subject,
        body=email_data.body
    )

    # Save to database using Email model directly
    db_email = Email(
        sender=email_data.sender,
        subject=email_data.subject,
        body=email_data.body,
        category=analysis.get("category", "General Inquiry"),
        priority=analysis.get("priority", "Low"),
        sentiment=analysis.get("sentiment", "Neutral"),
        escalation=analysis.get("escalation", "No"),
        sla=analysis.get("sla", "24h"),
        confidence=int(analysis.get("confidence", 75)),
        ai_reply=analysis.get("ai_reply", ""),
        suggested_replies=analysis.get("suggested_replies", ""),
        suggested_actions=analysis.get("suggested_actions", ""),
        kb_context=analysis.get("kb_context", ""),
        status="Triaged",
        timeline="\n".join(timeline_steps)
    )

    db.add(db_email)
    db.commit()
    db.refresh(db_email)

    return db_email