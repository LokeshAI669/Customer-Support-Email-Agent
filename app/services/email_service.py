from app import crud, schemas

def process_email(db, email: schemas.EmailCreate):
    body_lower = email.body.lower()
    subject_lower = email.subject.lower()

    category = "General Inquiry"
    priority = "Low"
    sentiment = "Neutral"
    confidence = 75
    kb_context = "General support inquiries are answered within 24 hours."
    ai_reply = (
        "Hi,\n\n"
        "Thank you for reaching out. We’ve received your message and our team will respond soon.\n\n"
        "Best regards,\nSupport Team"
    )
    suggested_replies = (
        "1. Thank you for contacting support.\n"
        "2. We have received your request.\n"
        "3. Our team will get back to you shortly."
    )

    if "refund" in body_lower or "charged" in body_lower or "billing" in subject_lower:
        category = "Billing"
        priority = "High"
        sentiment = "Negative"
        confidence = 93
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

    elif "login" in body_lower or "password" in body_lower:
        category = "Account Access"
        priority = "Medium"
        sentiment = "Neutral"
        confidence = 88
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

    elif "bug" in body_lower or "error" in body_lower or "issue" in body_lower:
        category = "Technical Support"
        priority = "Medium"
        sentiment = "Negative"
        confidence = 86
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

    timeline = (
        "1. Email Received\n"
        "2. Category Classified\n"
        "3. Priority Assigned\n"
        "4. Sentiment Tagged\n"
        "5. Confidence Calculated\n"
        "6. KB Context Retrieved\n"
        "7. Reply Draft Generated\n"
        "8. Marked Responded"
    )

    email_data = {
        "sender": email.sender,
        "subject": email.subject,
        "body": email.body,
        "category": category,
        "priority": priority,
        "sentiment": sentiment,
        "status": "Responded",
        "confidence": confidence,
        "ai_reply": ai_reply,
        "suggested_replies": suggested_replies,
        "kb_context": kb_context,
        "timeline": timeline
    }

    return crud.create_email(db, email_data)