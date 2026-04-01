from app import crud, schemas

def process_email(db, email: schemas.EmailCreate):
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

    # -------- RULE ENGINE --------
    if "refund" in text or "charged" in text or "billing" in text:
        category = "Billing"
        priority = "High"
        sentiment = "Negative"
        confidence = 93
        escalation = "Yes"
        sla = "4h"
        kb_context = "Refunds are available for duplicate charges. Ask for billing date and transaction ID."
        ai_reply = (
            "Hi,\n\n"
            "Thank you for contacting us. I'm sorry to hear you were charged twice.\n\n"
            "We can help review your billing issue and refund eligibility. "
            "Please share your billing date and transaction ID so we can assist further.\n\n"
            "Best regards,\nSupport Team"
        )
        suggested_replies = (
            "1. Please share your transaction ID.\n"
            "2. Kindly send the billing date and invoice screenshot.\n"
            "3. We can review your duplicate charge and refund eligibility."
        )
        suggested_actions = (
            "1. Verify billing history.\n"
            "2. Check duplicate charge logs.\n"
            "3. Confirm refund eligibility.\n"
            "4. Escalate to billing if needed."
        )

    elif "login" in text or "password" in text:
        category = "Account Access"
        priority = "Medium"
        sentiment = "Neutral"
        confidence = 88
        escalation = "No"
        sla = "8h"
        kb_context = "Users can reset passwords using the Forgot Password option."
        ai_reply = (
            "Hi,\n\n"
            "Thanks for reaching out. If you're having trouble logging in, "
            "please try using the 'Forgot Password' option.\n\n"
            "Best regards,\nSupport Team"
        )
        suggested_replies = (
            "1. Please try the Forgot Password option.\n"
            "2. Clear browser cache and retry login.\n"
            "3. If the issue continues, share a screenshot."
        )
        suggested_actions = (
            "1. Ask user to reset password.\n"
            "2. Verify account status.\n"
            "3. Check login service health."
        )

    elif "bug" in text or "error" in text or "issue" in text:
        category = "Technical Support"
        priority = "Medium"
        sentiment = "Negative"
        confidence = 86
        escalation = "Yes"
        sla = "12h"
        kb_context = "Technical issues should be logged and investigated by the engineering team."
        ai_reply = (
            "Hi,\n\n"
            "Thank you for reporting this issue. We understand how frustrating this can be.\n\n"
            "Our team will investigate the problem and get back to you shortly.\n\n"
            "Best regards,\nSupport Team"
        )
        suggested_replies = (
            "1. Please share the exact error message.\n"
            "2. Kindly provide steps to reproduce the issue.\n"
            "3. Attach a screenshot if possible."
        )
        suggested_actions = (
            "1. Capture logs.\n"
            "2. Reproduce issue.\n"
            "3. Assign to engineering if required."
        )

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

    email_data = {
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

    return crud.create_email(db, email_data)