# AI-Powered Customer Support Email Agent

An AI-powered customer support email triage system built using **FastAPI**, **SQLite**, **SQLAlchemy**, **Python**, and **Anthropic Claude AI**.

This project simulates how customer support teams can automate incoming email handling by classifying customer issues, assigning priority, estimating SLA, generating reply drafts, and managing everything through an inbox and analytics dashboard.

---

## Features

- Submit mock customer support emails
- Automatic email classification
  - Technical Issue
  - Bug Report
  - Billing
  - Feature Request
  - General Inquiry
- Priority detection
  - Critical / High / Medium / Low
- Sentiment tagging
  - Positive / Neutral / Negative / Frustrated
- Escalation detection
- SLA assignment
- AI-generated reply draft
- Suggested canned replies
- Suggested support actions
- Confidence score
- Knowledge-base context
- Inbox dashboard
- Search and filters
- Status badges
- Email detail view
- Agent action timeline
- Analytics dashboard
- CSV export

---

## Project Idea

Customer support teams often receive repetitive emails such as:

- refund requests
- billing complaints
- login issues
- technical errors
- bug reports
- feature requests
- general inquiries

This project helps automate that workflow by analyzing incoming emails and preparing support responses automatically.

---

## How It Works

### 1. User submits an email
The user enters:
- sender email
- subject
- message body

### 2. System processes the email
The system automatically:
- identifies the issue category
- assigns priority
- detects sentiment
- decides escalation
- assigns SLA
- generates a reply draft
- creates suggested replies
- generates support actions
- calculates a confidence score

### 3. Email is stored in database
All processed emails are saved in SQLite.

### 4. Dashboard view
The support inbox dashboard allows users to:
- search emails
- filter by category / priority / status
- view detailed analysis
- export data to CSV
- track analytics visually

---

## Tech Stack

- **Python**
- **FastAPI**
- **SQLite**
- **SQLAlchemy**
- **Pydantic**
- **Anthropic Claude API**
- **HTML / CSS / JavaScript**
- **Chart.js**
- **Rule-Based + AI Hybrid Classification**

---

## Project Structure

```bash
Customer-Support-Email-Agent/
│
├── app/
│   ├── api/
│   │   └── emails.py
│   ├── services/
│   │   └── email_service.py
│   ├── templates/
│   ├── database.py
│   ├── models.py
│   ├── schemas.py
│   └── crud.py
│
├── run.py
├── requirements.txt
├── .env
├── .gitignore
└── README.md
```

---

## Run Locally

### 1. Clone the repository

```bash
git clone https://github.com/LokeshAI669/Customer-Support-Email-Agent.git
cd Customer-Support-Email-Agent
```

### 2. Create virtual environment

```bash
python -m venv venv
```

### 3. Activate virtual environment

#### Windows
```bash
venv\Scripts\activate
```

#### Mac / Linux
```bash
source venv/bin/activate
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

### 5. Create `.env` file

```env
ANTHROPIC_API_KEY=your_api_key_here
```

### 6. Run the app

```bash
python run.py
```

### 7. Open in browser

```bash
http://127.0.0.1:8000/ui/test-email
```

---

## Main Routes

### UI Routes
- `/ui/test-email`
- `/ui/inbox`
- `/ui/analytics`
- `/ui/email/{id}`
- `/ui/export-csv`

### API Routes
- `/api/emails/test`
- `/api/emails`
- `/api/emails/{email_id}`
- `/api/analytics`

---

## Future Improvements

- Gmail / Outlook integration
- Real-time email fetching
- Admin login system
- Ticket assignment
- Multi-user workflow
- Deployment (Render / Railway / AWS)

---

## Author

**Lokesh Reddy**

GitHub: https://github.com/LokeshAI669
