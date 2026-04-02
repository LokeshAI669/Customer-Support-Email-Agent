from fastapi import APIRouter, Depends, Form
from fastapi.responses import HTMLResponse, StreamingResponse, JSONResponse
from sqlalchemy.orm import Session
from io import StringIO
from collections import Counter
import csv
import os

from app.database import get_db
from app import crud, schemas
from app.services.email_service import process_email

router = APIRouter()

# ---------------- API ROUTES ---------------- #

@router.post("/api/emails/test", response_model=schemas.EmailResponse, tags=["Emails"])
def test_email(email: schemas.EmailCreate, db: Session = Depends(get_db)):
    return process_email(db, email)

@router.get("/api/emails", response_model=list[schemas.EmailResponse], tags=["Emails"])
def list_emails(db: Session = Depends(get_db)):
    return crud.get_emails(db)

@router.get("/api/emails/{email_id}", response_model=schemas.EmailResponse, tags=["Emails"])
def get_email(email_id: int, db: Session = Depends(get_db)):
    return crud.get_email(db, email_id)

# ---------------- API: ANALYTICS ---------------- #

@router.get("/api/analytics", tags=["Analytics"])
def get_analytics(db: Session = Depends(get_db)):
    emails = crud.get_emails(db)

    if not emails:
        return JSONResponse({
            "total": 0,
            "escalated": 0,
            "avg_confidence": 0,
            "by_category": {},
            "by_priority": {},
            "by_sentiment": {},
            "sla_breakdown": {}
        })

    return JSONResponse({
        "total": len(emails),
        "escalated": sum(1 for e in emails if e.escalation == "Yes"),
        "avg_confidence": round(
            sum(e.confidence for e in emails) / len(emails), 1
        ),
        "by_category": dict(Counter(e.category for e in emails)),
        "by_priority": dict(Counter(e.priority for e in emails)),
        "by_sentiment": dict(Counter(e.sentiment for e in emails)),
        "sla_breakdown": dict(Counter(e.sla for e in emails))
    })

# ---------------- UI: ANALYTICS ---------------- #

@router.get("/ui/analytics", response_class=HTMLResponse, tags=["UI"])
def analytics_page():
    paths = [
        "app/templates/analytics.html",
        "templates/analytics.html",
        os.path.join(os.path.dirname(__file__), "..", "templates", "analytics.html"),
        os.path.join(os.path.dirname(__file__), "templates", "analytics.html"),
    ]

    for path in paths:
        if os.path.exists(path):
            try:
                with open(path, "r", encoding="utf-8", errors="replace") as f:
                    return HTMLResponse(content=f.read())
            except Exception as e:
                return HTMLResponse(
                    content=f"<h1>Error loading analytics page</h1><pre>{str(e)}</pre>",
                    status_code=500
                )

    # If file not found anywhere, return inline analytics page
    html = """
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="UTF-8">
        <title>SupportPilot Analytics</title>
        <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
        <style>
            body { font-family: Arial; background:#f5f7fb; padding:40px; }
            h1 { color:#1e3a5f; }
            .stats { display:grid; grid-template-columns:repeat(4,1fr); gap:16px; margin-bottom:30px; }
            .stat { padding:20px; border-radius:14px; text-align:center; }
            .stat h2 { font-size:2.5em; margin:0; }
            .blue { background:#dbeafe; color:#1d4ed8; }
            .red { background:#fee2e2; color:#b91c1c; }
            .green { background:#dcfce7; color:#166534; }
            .yellow { background:#fef3c7; color:#92400e; }
            .charts { display:grid; grid-template-columns:1fr 1fr; gap:24px; }
            .card { background:white; padding:24px; border-radius:16px;
                    box-shadow:0 4px 12px rgba(0,0,0,.08); }
            a { color:#2563eb; text-decoration:none; }
        </style>
    </head>
    <body>
        <h1>📊 SupportPilot Analytics</h1>
        <p><a href="/ui/inbox">← Back to Inbox</a> | <a href="/ui/test-email">Submit Email</a></p>

        <div class="stats">
            <div class="stat blue">
                <p>Total Tickets</p>
                <h2 id="total">-</h2>
            </div>
            <div class="stat red">
                <p>Escalated</p>
                <h2 id="escalated">-</h2>
            </div>
            <div class="stat green">
                <p>Avg Confidence</p>
                <h2 id="confidence">-</h2>
            </div>
            <div class="stat yellow">
                <p>Critical Tickets</p>
                <h2 id="critical">-</h2>
            </div>
        </div>

        <div class="charts">
            <div class="card">
                <h3>Tickets by Category</h3>
                <canvas id="categoryChart"></canvas>
            </div>
            <div class="card">
                <h3>Tickets by Priority</h3>
                <canvas id="priorityChart"></canvas>
            </div>
            <div class="card">
                <h3>Tickets by Sentiment</h3>
                <canvas id="sentimentChart"></canvas>
            </div>
            <div class="card">
                <h3>SLA Breakdown</h3>
                <canvas id="slaChart"></canvas>
            </div>
        </div>

        <script>
            fetch('/api/analytics')
                .then(r => r.json())
                .then(data => {
                    document.getElementById('total').textContent = data.total;
                    document.getElementById('escalated').textContent = data.escalated;
                    document.getElementById('confidence').textContent = data.avg_confidence + '%';
                    document.getElementById('critical').textContent = data.by_priority['Critical'] || 0;

                    new Chart(document.getElementById('categoryChart'), {
                        type: 'doughnut',
                        data: {
                            labels: Object.keys(data.by_category),
                            datasets: [{
                                data: Object.values(data.by_category),
                                backgroundColor: ['#3b82f6','#ef4444','#10b981','#f59e0b','#8b5cf6']
                            }]
                        }
                    });

                    new Chart(document.getElementById('priorityChart'), {
                        type: 'bar',
                        data: {
                            labels: Object.keys(data.by_priority),
                            datasets: [{
                                label: 'Tickets',
                                data: Object.values(data.by_priority),
                                backgroundColor: ['#10b981','#f59e0b','#ef4444','#7f1d1d']
                            }]
                        }
                    });

                    new Chart(document.getElementById('sentimentChart'), {
                        type: 'pie',
                        data: {
                            labels: Object.keys(data.by_sentiment),
                            datasets: [{
                                data: Object.values(data.by_sentiment),
                                backgroundColor: ['#10b981','#94a3b8','#f59e0b','#ef4444']
                            }]
                        }
                    });

                    new Chart(document.getElementById('slaChart'), {
                        type: 'bar',
                        data: {
                            labels: Object.keys(data.sla_breakdown),
                            datasets: [{
                                label: 'Tickets',
                                data: Object.values(data.sla_breakdown),
                                backgroundColor: '#3b82f6'
                            }]
                        }
                    });
                })
                .catch(err => {
                    document.body.innerHTML += `<p style="color:red;">Analytics load failed: ${err}</p>`;
                });
        </script>
    </body>
    </html>
    """
    return HTMLResponse(content=html)

# ---------------- UI: TEST EMAIL ---------------- #

@router.get("/ui/test-email", response_class=HTMLResponse, tags=["UI"])
def test_email_page():
    html = """
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="UTF-8">
        <title>Test Email</title>
        <style>
            body { font-family: Arial, sans-serif; background:#f5f7fb; padding:40px; }
            .card { max-width:700px; margin:auto; background:white; padding:24px; border-radius:16px; box-shadow:0 8px 24px rgba(0,0,0,.08); }
            input, textarea { width:100%; padding:12px; margin-top:8px; margin-bottom:16px; border:1px solid #ddd; border-radius:10px; }
            button { width:100%; padding:12px; border:none; border-radius:10px; background:#2563eb; color:white; font-weight:700; cursor:pointer; }
            a { text-decoration:none; color:#2563eb; }
        </style>
    </head>
    <body>
        <div class="card">
            <h1>SupportPilot - Customer Support Email Agent</h1>
            <p>Submit a mock customer email to test the support triage system.</p>
            <form method="post" action="/ui/test-email">
                <label>Sender Email</label>
                <input type="email" name="sender" placeholder="john@example.com" required>

                <label>Subject</label>
                <input type="text" name="subject" placeholder="Refund Request" required>

                <label>Email Body</label>
                <textarea name="body" rows="8" placeholder="Write your message..." required></textarea>

                <button type="submit">Submit Test Email</button>
            </form>
            <p style="margin-top:16px;">
                <a href="/ui/inbox">Go to Inbox</a> |
                <a href="/ui/analytics">📊 Analytics</a>
            </p>
        </div>
    </body>
    </html>
    """
    return HTMLResponse(content=html)


@router.post("/ui/test-email", response_class=HTMLResponse, tags=["UI"])
def submit_test_email(
    sender: str = Form(...),
    subject: str = Form(...),
    body: str = Form(...),
    db: Session = Depends(get_db)
):
    try:
        email_data = schemas.EmailCreate(sender=sender, subject=subject, body=body)
        result = process_email(db, email_data)

        suggested_html = "<br>".join(result.suggested_replies.split("\n"))
        actions_html = "<br>".join(result.suggested_actions.split("\n"))
        timeline_html = "<br>".join(result.timeline.split("\n"))

        html = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="UTF-8">
            <title>Email Result</title>
            <style>
                body {{ font-family: Arial, sans-serif; background:#f5f7fb; padding:40px; }}
                .wrap {{ max-width:1200px; margin:auto; display:grid; grid-template-columns:1fr 1fr; gap:24px; }}
                .card {{ background:white; padding:24px; border-radius:16px; box-shadow:0 8px 24px rgba(0,0,0,.08); }}
                .badge {{ display:inline-block; padding:6px 12px; border-radius:999px; font-size:12px; font-weight:bold; }}
                .high {{ background:#fee2e2; color:#b91c1c; }}
                .medium {{ background:#fef3c7; color:#92400e; }}
                .low {{ background:#dcfce7; color:#166534; }}
                .critical {{ background:#7f1d1d; color:#fff; }}
                .triaged {{ background:#dbeafe; color:#1d4ed8; }}
                .yes {{ background:#fee2e2; color:#b91c1c; }}
                .no {{ background:#dcfce7; color:#166534; }}
                pre {{ white-space:pre-wrap; }}
                a {{ text-decoration:none; color:#2563eb; }}
            </style>
        </head>
        <body>
            <div class="wrap">
                <div class="card">
                    <h2>Customer Email</h2>
                    <p><strong>From:</strong> {result.sender}</p>
                    <p><strong>Subject:</strong> {result.subject}</p>
                    <p><strong>Body:</strong><br>{result.body}</p>
                </div>

                <div>
                    <div class="card" style="margin-bottom:24px;">
                        <h2>AI Analysis</h2>
                        <p><strong>Category:</strong> {result.category}</p>
                        <p><strong>Priority:</strong> <span class="badge {result.priority.lower()}">{result.priority}</span></p>
                        <p><strong>Sentiment:</strong> {result.sentiment}</p>
                        <p><strong>Status:</strong> <span class="badge triaged">{result.status}</span></p>
                        <p><strong>Confidence:</strong> {result.confidence}%</p>
                        <p><strong>SLA:</strong> {result.sla}</p>
                        <p><strong>Escalation:</strong> <span class="badge {result.escalation.lower()}">{result.escalation}</span></p>
                    </div>

                    <div class="card" style="margin-bottom:24px;">
                        <h2>Knowledge Base Context</h2>
                        <pre>{result.kb_context}</pre>
                    </div>

                    <div class="card" style="margin-bottom:24px;">
                        <h2>Suggested Replies</h2>
                        <p>{suggested_html}</p>
                    </div>

                    <div class="card" style="margin-bottom:24px;">
                        <h2>Suggested Actions</h2>
                        <p>{actions_html}</p>
                    </div>

                    <div class="card" style="margin-bottom:24px;">
                        <h2>Agent Actions Timeline</h2>
                        <p>{timeline_html}</p>
                    </div>

                    <div class="card">
                        <h2>AI Reply Draft</h2>
                        <pre>{result.ai_reply}</pre>
                    </div>
                </div>
            </div>

            <p style="margin-top:24px;">
                <a href="/ui/test-email">← Back to Test Email</a> |
                <a href="/ui/inbox">Inbox</a> |
                <a href="/ui/analytics">📊 Analytics</a>
            </p>
        </body>
        </html>
        """
        return HTMLResponse(content=html)

    except Exception as e:
        return HTMLResponse(
            content=f"<h1>Error while processing email</h1><pre>{str(e)}</pre>",
            status_code=500
        )

# ---------------- UI: INBOX ---------------- #

@router.get("/ui/inbox", response_class=HTMLResponse, tags=["UI"])
def inbox_page(
    db: Session = Depends(get_db),
    q: str = "",
    status: str = "",
    category: str = "",
    priority: str = ""
):
    emails = crud.get_emails(db)

    filtered = []
    for email in emails:
        if q and q.lower() not in (email.sender.lower() + " " + email.subject.lower()):
            continue
        if status and email.status != status:
            continue
        if category and email.category != category:
            continue
        if priority and email.priority != priority:
            continue
        filtered.append(email)

    total = len(emails)
    new_count = len([e for e in emails if e.status == "New"])
    triaged = len([e for e in emails if e.status == "Triaged"])
    escalated = len([e for e in emails if e.escalation == "Yes"])

    rows = ""
    for email in filtered:
        if email.priority == "Critical":
            priority_class = "critical"
        elif email.priority == "High":
            priority_class = "high"
        elif email.priority == "Medium":
            priority_class = "medium"
        else:
            priority_class = "low"

        esc_class = "yes" if email.escalation == "Yes" else "no"

        rows += f"""
        <tr onclick="window.location='/ui/email/{email.id}'" style="cursor:pointer;">
            <td>{email.id}</td>
            <td>{email.sender}</td>
            <td>{email.subject}</td>
            <td>{email.category}</td>
            <td><span class="badge {priority_class}">{email.priority}</span></td>
            <td><span class="badge triaged">{email.status}</span></td>
            <td>{email.confidence}%</td>
            <td>{email.sla}</td>
            <td><span class="badge {esc_class}">{email.escalation}</span></td>
            <td>{email.created_at.strftime('%Y-%m-%d %H:%M')}</td>
        </tr>
        """

    html = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="UTF-8">
        <title>Inbox</title>
        <style>
            body {{ font-family: Arial, sans-serif; background:#f5f7fb; padding:40px; }}
            .card {{ max-width:1350px; margin:auto; background:white; padding:24px; border-radius:16px; box-shadow:0 8px 24px rgba(0,0,0,.08); }}
            .stats {{ display:grid; grid-template-columns:repeat(4,1fr); gap:16px; margin-bottom:24px; }}
            .stat {{ padding:18px; border-radius:14px; color:#111; font-weight:bold; }}
            .blue {{ background:#dbeafe; }}
            .yellow {{ background:#fef3c7; }}
            .green {{ background:#dcfce7; }}
            .red {{ background:#fee2e2; }}
            input, select {{ padding:10px; border:1px solid #ddd; border-radius:10px; margin-right:8px; }}
            button {{ padding:10px 16px; border:none; border-radius:10px; background:#2563eb; color:white; cursor:pointer; }}
            table {{ width:100%; border-collapse:collapse; margin-top:20px; }}
            th, td {{ padding:12px; border-bottom:1px solid #eee; text-align:left; }}
            tr:hover {{ background:#f9fbff; }}
            .badge {{ display:inline-block; padding:6px 12px; border-radius:999px; font-size:12px; font-weight:bold; }}
            .critical {{ background:#7f1d1d; color:#fff; }}
            .high {{ background:#fee2e2; color:#b91c1c; }}
            .medium {{ background:#fef3c7; color:#92400e; }}
            .low {{ background:#dcfce7; color:#166534; }}
            .triaged {{ background:#dbeafe; color:#1d4ed8; }}
            .yes {{ background:#fee2e2; color:#b91c1c; }}
            .no {{ background:#dcfce7; color:#166534; }}
            a {{ text-decoration:none; color:#2563eb; }}
        </style>
    </head>
    <body>
        <div class="card">
            <h1>SupportPilot Inbox Dashboard</h1>
            <p>
                <a href="/ui/test-email">← Back to Test Email</a> |
                <a href="/ui/export-csv">Export CSV</a> |
                <a href="/ui/analytics">📊 Analytics</a>
            </p>

            <div class="stats">
                <div class="stat blue">Total Tickets<br><h2>{total}</h2></div>
                <div class="stat yellow">New<br><h2>{new_count}</h2></div>
                <div class="stat green">Triaged<br><h2>{triaged}</h2></div>
                <div class="stat red">Escalated<br><h2>{escalated}</h2></div>
            </div>

            <form method="get" action="/ui/inbox">
                <input type="text" name="q" placeholder="Search by sender or subject..." value="{q}">
                <select name="status">
                    <option value="">All Status</option>
                    <option value="New" {"selected" if status=="New" else ""}>New</option>
                    <option value="Triaged" {"selected" if status=="Triaged" else ""}>Triaged</option>
                </select>
                <select name="category">
                    <option value="">All Categories</option>
                    <option value="Billing" {"selected" if category=="Billing" else ""}>Billing</option>
                    <option value="Technical Issue" {"selected" if category=="Technical Issue" else ""}>Technical Issue</option>
                    <option value="Bug Report" {"selected" if category=="Bug Report" else ""}>Bug Report</option>
                    <option value="Feature Request" {"selected" if category=="Feature Request" else ""}>Feature Request</option>
                    <option value="General Inquiry" {"selected" if category=="General Inquiry" else ""}>General Inquiry</option>
                </select>
                <select name="priority">
                    <option value="">All Priority</option>
                    <option value="Critical" {"selected" if priority=="Critical" else ""}>Critical</option>
                    <option value="High" {"selected" if priority=="High" else ""}>High</option>
                    <option value="Medium" {"selected" if priority=="Medium" else ""}>Medium</option>
                    <option value="Low" {"selected" if priority=="Low" else ""}>Low</option>
                </select>
                <button type="submit">Apply</button>
            </form>

            <table>
                <thead>
                    <tr>
                        <th>ID</th><th>From</th><th>Subject</th><th>Category</th>
                        <th>Priority</th><th>Status</th><th>Confidence</th>
                        <th>SLA</th><th>Escalation</th><th>Received</th>
                    </tr>
                </thead>
                <tbody>
                    {rows if rows else "<tr><td colspan='10'>No emails found</td></tr>"}
                </tbody>
            </table>
        </div>
    </body>
    </html>
    """
    return HTMLResponse(content=html)

# ---------------- UI: EMAIL DETAIL ---------------- #

@router.get("/ui/email/{email_id}", response_class=HTMLResponse, tags=["UI"])
def email_detail_page(email_id: int, db: Session = Depends(get_db)):
    email = crud.get_email(db, email_id)

    if not email:
        return HTMLResponse("<h1>Email not found</h1>", status_code=404)

    suggested_html = "<br>".join(email.suggested_replies.split("\n"))
    actions_html = "<br>".join(email.suggested_actions.split("\n"))
    timeline_html = "<br>".join(email.timeline.split("\n"))

    html = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="UTF-8">
        <title>Email Detail</title>
        <style>
            body {{ font-family: Arial, sans-serif; background:#f5f7fb; padding:40px; }}
            .wrap {{ max-width:1200px; margin:auto; display:grid; grid-template-columns:1fr 1fr; gap:24px; }}
            .card {{ background:white; padding:24px; border-radius:16px; box-shadow:0 8px 24px rgba(0,0,0,.08); }}
            .badge {{ display:inline-block; padding:6px 12px; border-radius:999px; font-size:12px; font-weight:bold; }}
            .critical {{ background:#7f1d1d; color:#fff; }}
            .high {{ background:#fee2e2; color:#b91c1c; }}
            .medium {{ background:#fef3c7; color:#92400e; }}
            .low {{ background:#dcfce7; color:#166534; }}
            .triaged {{ background:#dbeafe; color:#1d4ed8; }}
            .yes {{ background:#fee2e2; color:#b91c1c; }}
            .no {{ background:#dcfce7; color:#166534; }}
            pre {{ white-space:pre-wrap; }}
            a {{ text-decoration:none; color:#2563eb; }}
        </style>
    </head>
    <body>
        <div class="wrap">
            <div class="card">
                <h2>Customer Email</h2>
                <p><strong>From:</strong> {email.sender}</p>
                <p><strong>Subject:</strong> {email.subject}</p>
                <p><strong>Body:</strong><br>{email.body}</p>
            </div>

            <div>
                <div class="card" style="margin-bottom:24px;">
                    <h2>AI Analysis</h2>
                    <p><strong>Category:</strong> {email.category}</p>
                    <p><strong>Priority:</strong> <span class="badge {email.priority.lower()}">{email.priority}</span></p>
                    <p><strong>Sentiment:</strong> {email.sentiment}</p>
                    <p><strong>Status:</strong> <span class="badge triaged">{email.status}</span></p>
                    <p><strong>Confidence:</strong> {email.confidence}%</p>
                    <p><strong>SLA:</strong> {email.sla}</p>
                    <p><strong>Escalation:</strong> <span class="badge {email.escalation.lower()}">{email.escalation}</span></p>
                </div>

                <div class="card" style="margin-bottom:24px;">
                    <h2>Knowledge Base Context</h2>
                    <pre>{email.kb_context}</pre>
                </div>

                <div class="card" style="margin-bottom:24px;">
                    <h2>Suggested Replies</h2>
                    <p>{suggested_html}</p>
                </div>

                <div class="card" style="margin-bottom:24px;">
                    <h2>Suggested Actions</h2>
                    <p>{actions_html}</p>
                </div>

                <div class="card" style="margin-bottom:24px;">
                    <h2>Agent Actions Timeline</h2>
                    <p>{timeline_html}</p>
                </div>

                <div class="card">
                    <h2>AI Reply Draft</h2>
                    <pre>{email.ai_reply}</pre>
                </div>
            </div>
        </div>

        <p style="margin-top:24px;">
            <a href="/ui/inbox">← Back to Inbox</a> |
            <a href="/ui/analytics">📊 Analytics</a>
        </p>
    </body>
    </html>
    """
    return HTMLResponse(content=html)

# ---------------- UI: EXPORT CSV ---------------- #

@router.get("/ui/export-csv", tags=["UI"])
def export_csv(db: Session = Depends(get_db)):
    emails = crud.get_emails(db)

    output = StringIO()
    writer = csv.writer(output)
    writer.writerow([
        "ID", "Sender", "Subject", "Category", "Priority", "Sentiment",
        "Status", "Confidence", "Escalation", "SLA", "Created At"
    ])

    for email in emails:
        writer.writerow([
            email.id,
            email.sender,
            email.subject,
            email.category,
            email.priority,
            email.sentiment,
            email.status,
            email.confidence,
            email.escalation,
            email.sla,
            email.created_at
        ])

    output.seek(0)

    return StreamingResponse(
        iter([output.getvalue()]),
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=emails.csv"}
    )