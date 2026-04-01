# AI-Powered Customer Support Email Agent

An AI-style customer support email automation system built using **FastAPI**, **SQLite**, **SQLAlchemy**, and **Python**.

This project simulates how customer support teams can automate incoming email handling by classifying issues, assigning priority, generating reply drafts, and managing everything in an inbox dashboard.

---

## 🚀 Features

- Submit mock customer support emails
- Automatic email classification
  - Billing
  - Technical Support
  - Account Access
  - General Inquiry
- Priority detection
  - High / Medium / Low
- Sentiment tagging
  - Positive / Neutral / Negative
- AI-style reply draft generation
- Suggested canned replies
- Confidence score
- Knowledge-base context
- Inbox dashboard
- Search and filters
- Status badges
- Email detail view
- Agent action timeline
- CSV export

---

## 🧠 Project Idea

Customer support teams often receive repetitive emails such as:

- refund requests
- billing complaints
- login issues
- technical errors
- general inquiries

This project helps automate that workflow by analyzing emails and preparing support responses automatically.

---

## ⚙️ How It Works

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
- generates a reply draft
- creates suggested replies
- calculates a confidence score

### 3. Email is stored in database
All processed emails are saved in SQLite.

### 4. Dashboard view
The support inbox dashboard allows users to:
- search emails
- filter by category / priority / status
- view detailed analysis
- export data to CSV

---

## 🛠️ Tech Stack

- **Python**
- **FastAPI**
- **SQLite**
- **SQLAlchemy**
- **Pydantic**
- **HTML / CSS**
- **Rule-Based NLP Logic**

---

## 📂 Project Structure

```bash
Customer Support Email Agent/
│
├── app/
│   ├── api/
│   │   └── emails.py
│   ├── services/
│   │   └── email_service.py
│   ├── database.py
│   ├── models.py
│   ├── schemas.py
│   └── crud.py
│
├── run.py
├── requirements.txt
└── README.md
```

---

## ▶️ Run Locally

### 1. Clone the repository

```bash
git clone https://github.com/your-username/your-repo-name.git
cd your-repo-name
```

### 2. Create environment

```bash
conda create -n emailagent python=3.11 -y
conda activate emailagent
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Run the app

```bash
python run.py
```

### 5. Open in browser

```bash
http://127.0.0.1:8000/ui/test-email
```

---

## 📊 Example Use Cases

- Refund request classification
- Billing issue detection
- Login issue support automation
- Technical issue triage
- General inquiry handling

---

## 📌 Future Improvements

- OpenAI / LLM integration
- Gmail / Outlook email integration
- Admin login system
- Real-time analytics dashboard
- Auto email sending
- Role-based support access
- Better UI/UX

---

## 👨‍💻 Author

**Lokesh Reddy**

If you found this project useful, feel free to star ⭐ the repository.
