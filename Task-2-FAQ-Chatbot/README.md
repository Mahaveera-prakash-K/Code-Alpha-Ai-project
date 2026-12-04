# CodeAlpha Intern Desk — FAQ Chatbot (Task 2)

**CodeAlpha Artificial Intelligence Internship — Task 2: Chatbot for FAQs**

---

## 1. Project Overview

**CodeAlpha Intern Desk** is an AI-powered FAQ Chatbot designed to answer common questions about the CodeAlpha Artificial Intelligence Internship, project submissions, Python/Flask/React setup, Git/GitHub workflows, security best practices, and certificates. It uses an **NLTK** preprocessing pipeline paired with **Scikit-learn TF-IDF** vectorization and **cosine similarity** matching behind a modular Flask REST API and a responsive HTML5/CSS3/Vanilla JS interface.

---

## 2. Main Features

- **52-Entry Validated FAQ Knowledge Base:** Organized across 6 categories with 156 total question variants (`question` + `alternate_questions`).
- **Deterministic NLP Preprocessing:** Unicode normalization, contraction expansion, tokenization, punctuation stripping, negation-preserving stopword filtering, and WordNet lemmatization.
- **TF-IDF + Cosine Similarity Matching:** Ranks candidate FAQs across all question variations and returns the best match when `similarity_score >= 0.32`, or a safe fallback message otherwise.
- **Responsive Chat Interface:** Two-pane desktop reference desk and mobile topics drawer, welcome screen with starter questions, `Enter` to send / `Shift+Enter` for newline, typing indicator, **Copy answer**, **Clear chat**, and `sessionStorage` conversation persistence.
- **Accessible & Motion-Aware:** Semantic landmarks, `aria-live` regions, visible `:focus-visible` outlines, and `prefers-reduced-motion` support.
- **Safe Error Handling & CORS:** Input validation, 500-character message limit, 64 KB payload limit, restricted CORS origins, and zero `innerHTML` usage.

---

## 3. Technology Stack

- **Backend:** Python 3.12, Flask 3.1, Flask-CORS, Python-dotenv, Gunicorn
- **NLP & Matching:** NLTK 3.10, Scikit-learn 1.9 (`TfidfVectorizer`, `cosine_similarity`), NumPy
- **Frontend:** HTML5, CSS3, Vanilla JavaScript (ES6+)
- **Testing:** Pytest 9.2

---

## 4. Architecture Explanation

The frontend (`frontend/`) communicates with the Flask REST API (`backend/`) using the browser Fetch API. At startup, Flask loads and validates `backend/dataset/faqs.json`, preprocesses every primary and alternate question with `TextPreprocessor`, and fits a `TfidfVectorizer`. Incoming `POST /api/chat` requests are validated, transformed with the fitted vectorizer, scored via cosine similarity, and returned as structured JSON.

See [docs/architecture.md](./docs/architecture.md) for the Mermaid architecture diagram and request lifecycle.

---

## 5. Folder Structure

```text
Task-2-FAQ-Chatbot/
├── backend/
│   ├── dataset/
│   │   └── faqs.json
│   ├── nlp/
│   │   ├── __init__.py
│   │   ├── chatbot_engine.py
│   │   └── preprocessing.py
│   ├── routes/
│   │   ├── __init__.py
│   │   ├── chat.py
│   │   └── health.py
│   ├── tests/
│   │   ├── __init__.py
│   │   ├── eval_dataset.json
│   │   ├── test_chat.py
│   │   ├── test_chatbot_engine.py
│   │   ├── test_dataset.py
│   │   ├── test_frontend_qa.py
│   │   ├── test_health.py
│   │   └── test_preprocessing.py
│   ├── utils/
│   │   ├── __init__.py
│   │   ├── dataset_validator.py
│   │   ├── responses.py
│   │   └── validators.py
│   ├── .env.example
│   ├── Procfile
│   ├── app.py
│   ├── config.py
│   ├── gunicorn.conf.py
│   └── requirements.txt
├── docs/
│   └── architecture.md
├── frontend/
│   ├── css/
│   │   └── style.css
│   ├── js/
│   │   ├── config.js
│   │   └── script.js
│   ├── index.html
│   └── vercel.json
├── .gitignore
├── README.md
└── render.yaml
```

---

## 6. Installation Requirements

- **Python** 3.11 or 3.12 (`python3`, `python3-venv`, `pip`)
- **Modern web browser** (Chrome, Firefox, Edge, or Safari)
- **Node.js** (optional, used only for JS syntax checks in QA tests)

---

## 7. Python Virtual Environment Setup

```bash
cd Task-2-FAQ-Chatbot/backend
python3 -m venv venv
source venv/bin/activate
```

---

## 8. Dependency Installation

```bash
pip install -r requirements.txt
```

---

## 9. NLTK Resource Setup

Download the required NLTK corpora (`punkt_tab`, `stopwords`, `wordnet`) into `venv/nltk_data` (or your user NLTK data directory):

```bash
mkdir -p venv/nltk_data
chmod 700 venv/nltk_data
python -c "import nltk; d='venv/nltk_data'; [nltk.download(p, download_dir=d, quiet=True) for p in ('punkt_tab','stopwords','wordnet')]"
chmod -R go-w venv/nltk_data
```

*(Note: `TextPreprocessor` also includes deterministic fallbacks if an offline environment lacks NLTK corpora.)*

---

## 10. Backend Startup Instructions

Copy `.env.example` to `.env` if you want to customize settings:
```bash
cp .env.example .env
```

Start the Flask development server (port `5001`):
```bash
cd Task-2-FAQ-Chatbot/backend
source venv/bin/activate
python app.py
```

For production with Gunicorn:
```bash
gunicorn --config gunicorn.conf.py app:app
```

---

## 11. Frontend Startup Instructions

Serve the static frontend over HTTP (port `5500` matches the default `CORS_ORIGINS` in `backend/config.py`):

```bash
cd Task-2-FAQ-Chatbot/frontend
python3 -m http.server 5500
```

Open `http://localhost:5500` in your browser.

---

## 12. API Endpoint Documentation

### `GET /api/health`
Returns service health, FAQ count, and engine readiness.

### `POST /api/chat`
Matches a user question against the FAQ knowledge base.
- **Content-Type:** `application/json`
- **Validation:** `message` must be a non-empty string (`<= 500` characters).
- **Status Codes:** `200 OK`, `400 Bad Request`, `413 Payload Too Large`, `415 Unsupported Media Type`, `500 Internal Server Error`, `503 Service Unavailable`.

---

## 13. Example Request and Response

**Request:**
```bash
curl -X POST http://127.0.0.1:5001/api/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "How can I contact support?"}'
```

**Matched Response (`200 OK`):**
```json
{
  "success": true,
  "matched": true,
  "fallback": false,
  "faq_id": "faq-048",
  "category": "Support & Certificates",
  "matched_question": "How can I contact CodeAlpha support if I have an issue?",
  "similarity_score": 1.0,
  "answer": "Use the official CodeAlpha support email or community channel listed in your onboarding email, and include your registered name and intern ID.",
  "top_matches": [
    {
      "faq_id": "faq-048",
      "category": "Support & Certificates",
      "question": "How can I contact CodeAlpha support if I have an issue?",
      "matched_variant": "How can I contact CodeAlpha support if I have an issue?",
      "similarity_score": 1.0
    }
  ]
}
```

**Fallback Response (`200 OK`, `fallback: true`):**
```json
{
  "success": true,
  "matched": false,
  "fallback": true,
  "answer": "I couldn't find a closely matching FAQ for that question. Try rephrasing with keywords about the CodeAlpha internship, task submissions, technical setup, Git/GitHub, security, or certificates.",
  "top_matches": []
}
```

---

## 14. Test Instructions

Run the full Pytest suite (36 tests across API, matching engine, preprocessing, dataset validation, health, and frontend QA):

```bash
cd Task-2-FAQ-Chatbot/backend
./venv/bin/pytest -v
```

Verify dependency consistency:
```bash
./venv/bin/pip check
```

---

## 15. Limitations of TF-IDF and Cosine Similarity

- **Lexical Overlap Dependency:** TF-IDF relies on shared word and n-gram overlap rather than deep semantic understanding, so unseen synonyms (e.g., *"reimbursement"* vs. *"fee"*) may score lower unless included in `alternate_questions`.
- **Similarity Score Is Not a Calibrated Probability:** Cosine similarity values in `[0.0, 1.0]` measure vector angle alignment, not statistical certainty.
- **Fixed Threshold Trade-Off:** Raising `SIMILARITY_THRESHOLD` reduces false positives but can reject valid paraphrases; lowering it increases recall at the risk of weak matches.
- **Static Knowledge Base:** Answers come strictly from `dataset/faqs.json` without multi-turn conversational memory.

---

## 16. Screenshots

> Capture UI screenshots and save them in `docs/screenshots/` before final submission:
> - `docs/screenshots/desktop-welcome.png` — Desktop Welcome State & Suggested Topics
> - `docs/screenshots/desktop-chat.png` — Active Conversation with Matched FAQ & Score
> - `docs/screenshots/mobile-drawer.png` — Mobile Responsive Layout & Topics Drawer

---

## 17. Deployment Instructions

### Backend on Render (Python + Gunicorn)
1. Connect your GitHub repository in [Render](https://render.com/) using `Task-2-FAQ-Chatbot/render.yaml` (or create a Web Service with **Root Directory** `Task-2-FAQ-Chatbot/backend`).
2. **Build Command:**
   ```bash
   pip install -r requirements.txt && python -c "import nltk; nltk.download('punkt_tab', quiet=True); nltk.download('stopwords', quiet=True); nltk.download('wordnet', quiet=True)"
   ```
3. **Start Command:**
   ```bash
   gunicorn --config gunicorn.conf.py app:app
   ```
4. **Health Check Path:** `/api/health`
5. Set environment variables: `FLASK_ENV=production`, `FLASK_DEBUG=0`, `SIMILARITY_THRESHOLD=0.32`, and `CORS_ORIGINS=https://<your-vercel-domain>.vercel.app`.

### Frontend on Vercel (Static HTML/CSS/JS)
1. Update `Task-2-FAQ-Chatbot/frontend/js/config.js` with your Render backend URL:
   ```js
   window.FAQ_CHATBOT_CONFIG = {
     API_BASE_URL: "https://<your-render-service>.onrender.com/api",
   };
   ```
2. Import the repository in [Vercel](https://vercel.com/) with **Root Directory** set to `Task-2-FAQ-Chatbot/frontend` (no build step required; `vercel.json` adds security headers).
