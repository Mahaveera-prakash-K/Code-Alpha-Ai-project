# FAQ Chatbot — CodeAlpha AI Internship (Task 2)

Phase 1 project scaffold for the **CodeAlpha Artificial Intelligence Internship – Task 2: Chatbot for FAQs**.

## Tech Stack

- **Backend:** Python 3.12, Flask, Flask-CORS, Python-dotenv, Pytest
- **Frontend:** HTML5, CSS3, Vanilla JavaScript

## Folder Structure

```text
Task-2-FAQ-Chatbot/
├── backend/
│   ├── routes/
│   │   ├── __init__.py
│   │   └── health.py
│   ├── tests/
│   │   ├── __init__.py
│   │   └── test_health.py
│   ├── utils/
│   │   ├── __init__.py
│   │   └── responses.py
│   ├── .env.example
│   ├── app.py
│   ├── config.py
│   └── requirements.txt
├── frontend/
│   ├── css/
│   │   └── style.css
│   ├── js/
│   │   └── script.js
│   └── index.html
├── .gitignore
└── README.md
```

## Setup & Startup

### 1. Backend

```bash
cd Task-2-FAQ-Chatbot/backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
python app.py
```

Flask runs on `http://localhost:5001` with health check at `GET /api/health`.

### 2. Frontend

```bash
cd Task-2-FAQ-Chatbot/frontend
python3 -m http.server 5500
```

Open `http://localhost:5500` in your browser. The frontend automatically checks `GET /api/health` on load.

## Testing

```bash
cd Task-2-FAQ-Chatbot/backend
./venv/bin/pytest -v
```
