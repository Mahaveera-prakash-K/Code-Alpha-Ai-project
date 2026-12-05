# FAQ Desk — Local AI-Powered Conversational Chatbot

**CodeAlpha Artificial Intelligence Internship — Task 2**

---

## 1. Project Introduction

**FAQ Desk** is a local AI-powered conversational chatbot built with **Python 3.12**, **Flask**, **NLTK**, **Scikit-learn**, **Ollama (`llama3.2:3b`)**, and a responsive **HTML5 / CSS3 / Vanilla JS** frontend. It combines deterministic **TF-IDF + cosine similarity** FAQ retrieval with **local LLM** generation, supporting both grounded FAQ answers and general technical Q&A with session-isolated conversation memory.

---

## 2. Features

- **Dual Response Modes:**
  - **FAQ Mode:** Retrieves matching FAQ records from `backend/dataset/faqs.json` and grounds the local LLM response strictly in verified FAQ content (returning `matched_faq_id` and `category`).
  - **General AI Mode:** Answers programming, technical, and educational questions using local Ollama (`llama3.2:3b`) without claiming live internet access.
- **52-Entry Validated FAQ Knowledge Base:** 6 categories, 156 question variants, and tag metadata.
- **Session-Isolated Conversation Memory:** Supports follow-up questions with bounded per-session history (`10` messages) and `POST /api/chat/reset`.
- **Responsive UI (`FAQ Desk`):** Welcome screen, suggested prompts, `Enter` to send / `Shift+Enter` for newline, typing indicator, **FAQ Mode / General AI Mode** badges, timestamps, **Copy answer**, **Clear chat**, and mobile `Topics` drawer.
- **Security & Reliability:** Input validation, 500-char limit, 64 KB payload limit, sliding-window rate limiting (`60 req/min`), restricted CORS, safe DOM rendering (no `innerHTML`), and prompt-injection resistance.

---

## 3. Technology Stack

- **Frontend:** HTML5, CSS3, Vanilla JavaScript (ES6+), Fetch API
- **Backend:** Python 3.12, Flask 3.1, Flask-CORS, Requests, Python-dotenv, Gunicorn
- **Local AI:** Ollama (`llama3.2:3b` primary, `qwen2.5:1.5b` alternative)
- **NLP & Retrieval:** NLTK 3.10, Scikit-learn 1.9 (`TfidfVectorizer`, `cosine_similarity`), NumPy
- **Testing:** Pytest 9.2

---

## 4. Architecture

See [docs/architecture.md](./docs/architecture.md) for the Mermaid architecture diagram showing the request pipeline across `ConversationService`, `FAQRetriever`, and `AIService` (Ollama `/api/chat`).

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
│   │   ├── preprocessing.py
│   │   └── retrieval.py
│   ├── routes/
│   │   ├── __init__.py
│   │   ├── chat.py
│   │   └── health.py
│   ├── services/
│   │   ├── __init__.py
│   │   ├── ai_service.py
│   │   ├── conversation_service.py
│   │   └── faq_service.py
│   ├── tests/
│   │   ├── conftest.py
│   │   ├── eval_dataset.json
│   │   ├── test_ai_service.py
│   │   ├── test_chat.py
│   │   ├── test_chatbot_engine.py
│   │   ├── test_conversation.py
│   │   ├── test_dataset.py
│   │   ├── test_faq_service.py
│   │   ├── test_frontend_qa.py
│   │   ├── test_health.py
│   │   ├── test_preprocessing.py
│   │   └── test_retrieval.py
│   ├── utils/
│   │   ├── __init__.py
│   │   ├── dataset_validator.py
│   │   ├── rate_limiter.py
│   │   ├── responses.py
│   │   └── validators.py
│   ├── .env.example
│   ├── Procfile
│   ├── app.py
│   ├── config.py
│   ├── gunicorn.conf.py
│   └── requirements.txt
├── docs/
│   ├── screenshots/
│   └── architecture.md
├── frontend/
│   ├── assets/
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

## 6. Python Installation

Requires **Python 3.11+** (verified on **Python 3.12.3**).

## 7. Virtual Environment

```bash
cd Task-2-FAQ-Chatbot/backend
python3 -m venv venv
source venv/bin/activate
```

## 8. Backend Dependencies

```bash
pip install -r requirements.txt
```

## 9. NLTK Resource Setup

```bash
mkdir -p venv/nltk_data
chmod 700 venv/nltk_data
python -c "import nltk; d='venv/nltk_data'; [nltk.download(p, download_dir=d, quiet=True) for p in ('punkt_tab','stopwords','wordnet')]"
chmod -R go-w venv/nltk_data
```

## 10. Ollama Installation

```bash
curl -fsSL https://ollama.com/install.sh | sh
ollama serve
```

## 11. Ollama Model Download

```bash
ollama pull llama3.2:3b
ollama list
```
*(Alternative lightweight model: `ollama pull qwen2.5:1.5b` and set `OLLAMA_MODEL=qwen2.5:1.5b`.)*

## 12. Environment Variables

Copy `backend/.env.example` to `backend/.env`:
```env
FLASK_ENV=development
FLASK_DEBUG=1
PORT=5000
CORS_ORIGINS=http://localhost:5500,http://127.0.0.1:5500
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=llama3.2:3b
OLLAMA_TIMEOUT=120
SIMILARITY_THRESHOLD=0.32
MAX_MESSAGE_LENGTH=500
```

## 13. Backend Startup

```bash
cd Task-2-FAQ-Chatbot/backend
source venv/bin/activate
python app.py
```
Backend runs at `http://127.0.0.1:5000`.

## 14. Frontend Startup

```bash
cd Task-2-FAQ-Chatbot/frontend
python3 -m http.server 5500
```
Open `http://localhost:5500`.

## 15. API Endpoints

- `GET /api/health` — Returns `application`, `status`, `version`, `faq_count`, `ollama_reachable`, `model`, `model_available`.
- `POST /api/chat` — Accepts `{"message": "...", "session_id": "..."}`, returns `answer`, `response_mode` (`"faq"` or `"general"`), `matched_faq_id`, `category`, `model`, `session_id`.
- `POST /api/chat/reset` — Accepts `{"session_id": "..."}`, clears only that session's conversation history.

## 16. Example Request and Response

**Request:**
```bash
curl -X POST http://127.0.0.1:5000/api/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "What is machine learning?", "session_id": "example-session"}'
```

**Response (`200 OK`):**
```json
{
  "success": true,
  "answer": "Machine learning is a type of artificial intelligence that enables computers to learn from data without being explicitly programmed.",
  "response_mode": "general",
  "matched_faq_id": null,
  "category": null,
  "similarity_score": null,
  "model": "llama3.2:3b",
  "session_id": "example-session"
}
```

## 17. FAQ Mode

When `FAQRetriever` finds a match with cosine similarity `>= 0.32` (after OOV vocabulary coverage scaling), `ConversationService` routes to **FAQ Mode**, injecting the retrieved FAQ (`id`, `category`, `question`, `answer`) into the internal system prompt so `llama3.2:3b` answers naturally without inventing facts.

## 18. General AI Mode

When no FAQ meets the similarity threshold, `ConversationService` routes to **General AI Mode**, using `llama3.2:3b` for programming/technical explanations while acknowledging uncertainty and never claiming live web access.

## 19. Conversation Memory

`ConversationService` maintains an in-memory `OrderedDict` keyed by `session_id` (capped at `10` messages per session and `200` sessions). Sessions are strictly isolated and non-persistent across server restarts.

## 20. Testing

```bash
cd Task-2-FAQ-Chatbot/backend
./venv/bin/pytest -v
```
All 60 automated unit/API/QA tests mock Ollama HTTP calls so CI/offline test runs remain fast and deterministic.

## 21. Troubleshooting

- **`Ollama offline` in status badge:** Start Ollama with `ollama serve` and verify `curl http://localhost:11434/api/tags`.
- **`Model llama3.2:3b missing`:** Run `ollama pull llama3.2:3b`.
- **CORS errors:** Confirm `CORS_ORIGINS` in `backend/.env` matches your exact frontend origin (`http://localhost:5500`).

## 22. Limitations & Deployment Note

- **Local Ollama Requirement:** The Ollama model must run on the same machine or a properly secured, reachable host as the Flask backend. A cloud deployment (such as Render) cannot reach `http://localhost:11434` on your personal computer unless Ollama is hosted on a reachable, authenticated server.
- **In-Memory Sessions:** Conversation history resets when the Flask server restarts.
- **TF-IDF Lexical Retrieval:** Unseen synonyms not in `alternate_questions` fall back to General AI Mode.

## Screenshots

> Add UI screenshots in `docs/screenshots/`:
> - `docs/screenshots/desktop-faq-mode.png`
> - `docs/screenshots/desktop-general-mode.png`
> - `docs/screenshots/mobile-layout.png`
