import anthropic
import json
import os
from dotenv import load_dotenv

load_dotenv()

client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))

def analyze_email(subject: str, body: str) -> dict:
    response = client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=1000,
        messages=[{
            "role": "user",
            "content": f"""Analyze this customer support email.
Return ONLY valid JSON, nothing else:
{{
  "category": "Technical Issue|Billing|General Inquiry|Feature Request|Bug Report",
  "priority": "Low|Medium|High|Critical",
  "sentiment": "Positive|Neutral|Negative|Frustrated",
  "escalate": false,
  "sla_hours": 24,
  "confidence": 0.85,
  "suggested_reply": "write a helpful reply here",
  "suggested_actions": ["action 1", "action 2", "action 3"],
  "summary": "one line summary of the issue"
}}

Subject: {subject}
Body: {body}"""
        }]
    )
    
    text = response.content[0].text.strip()
    return json.loads(text)