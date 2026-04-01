import json
from langchain_openai import ChatOpenAI
from app.config import OPENAI_API_KEY
from app.prompts import CLASSIFIER_PROMPT, REPLY_PROMPT

llm = ChatOpenAI(
    model="gpt-4o-mini",
    temperature=0.3,
    api_key=OPENAI_API_KEY
)

def classify_email(subject: str, body: str):
    prompt = CLASSIFIER_PROMPT.format(subject=subject, body=body)
    response = llm.invoke(prompt)
    text = response.content.strip()

    try:
        return json.loads(text)
    except:
        return {
            "category": "general",
            "priority": "medium",
            "sentiment": "neutral"
        }

def generate_reply(subject: str, body: str, context: str):
    prompt = REPLY_PROMPT.format(subject=subject, body=body, context=context)
    response = llm.invoke(prompt)
    return response.content.strip()