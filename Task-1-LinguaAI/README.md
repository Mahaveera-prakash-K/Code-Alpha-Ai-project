# LinguaAI — AI-Powered Language Translation Web Application

**CodeAlpha Artificial Intelligence Internship — Task 1**

---

## Project Overview

**LinguaAI** is a full-stack, privacy-first AI language translation web application built with **React**, **TypeScript**, **Tailwind CSS**, **Python Flask**, and local **Ollama** running the **Llama 3.2 3B (`llama3.2:3b`)** model. It provides fast, zero-cost multilingual translation without paid APIs or external API keys.

---

## Features

- **Local LLM Translation (`llama3.2:3b`):** Powered by Ollama `/api/chat` (`stream: false`) with configurable model and URL.
- **Dynamic Multilingual Support:** Translate between 34+ languages (English, Tamil, Hindi, Spanish, French, German, Japanese, Arabic, and more).
- **Automatic Source Language Detection:** Select `Auto Detect` to automatically identify the input language.
- **Format & Meaning Preservation:** Preserves punctuation, names, numbers, and line breaks while returning only the translated text.
- **Language Swapping & Popular Chips:** Swap source and target languages (`Ctrl/Cmd + Shift + S`) or pick from popular targets and recent pairs.
- **Text-to-Speech (TTS):** Browser `SpeechSynthesis` playback and cancellation for both original and translated text.
- **Translation History & Favorites:** Stored locally in `localStorage` with search, reuse, delete, and Favorites filtering.
- **Copy & TXT Export:** Copy translated text or download formatted `.txt` files.
- **Light & Dark Themes:** Persistent theme toggle and responsive mobile layout.

---

## Technology Stack

- **Frontend:** React 18, TypeScript, Vite, Tailwind CSS, Axios, React Router, Lucide React, Vitest, React Testing Library
- **Backend:** Python 3.11+, Flask, Flask-CORS, Requests, Python-dotenv, Gunicorn, Pytest
- **AI Engine:** Ollama (`llama3.2:3b`)

---

## Project Structure

```text
Code-Alpha-Ai-project/
├── Task-1-LinguaAI/
│   ├── backend/
│   │   ├── routes/
│   │   ├── services/
│   │   ├── tests/
│   │   ├── utils/
│   │   ├── .env.example
│   │   ├── .env.production.example
│   │   ├── Procfile
│   │   ├── app.py
│   │   ├── config.py
│   │   ├── gunicorn.conf.py
│   │   └── requirements.txt
│   ├── frontend/
│   │   ├── public/
│   │   ├── src/
│   │   ├── .env.example
│   │   ├── .env.production.example
│   │   ├── package.json
│   │   ├── tailwind.config.js
│   │   ├── tsconfig.json
│   │   ├── vercel.json
│   │   ├── vite.config.ts
│   │   └── vitest.config.ts
│   ├── .gitignore
│   ├── DEPLOYMENT.md
│   ├── README.md
│   └── render.yaml
├── Task-2/
├── Task-3/
├── Task-4/
└── README.md
```

---

## Installation Instructions

### Prerequisites
- **Node.js** 18+ and **npm** 9+
- **Python** 3.11+
- **Ollama** installed locally

### 1. Ollama Installation and Model Setup

Install Ollama on Linux / macOS:
```bash
curl -fsSL https://ollama.com/install.sh | sh
```
Pull and verify the `llama3.2:3b` model:
```bash
ollama pull llama3.2:3b
ollama list
```
Ensure Ollama is running (default port `11434`):
```bash
ollama serve
```

### 2. Backend Setup

```bash
cd Task-1-LinguaAI/backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Default `backend/.env`:
```env
FLASK_ENV=development
FLASK_DEBUG=1
PORT=5000
FRONTEND_URL=http://localhost:5173
OLLAMA_URL=http://localhost:11434
OLLAMA_MODEL=llama3.2:3b
REQUEST_TIMEOUT=60
```

### 3. Frontend Setup

```bash
cd Task-1-LinguaAI/frontend
npm install
cp .env.example .env
```

---

## How to Run Frontend and Backend

### Start Backend
```bash
cd Task-1-LinguaAI/backend
source venv/bin/activate
python app.py
```
Backend runs at `http://localhost:5000` (`GET /api/health`, `GET /api/languages`, `POST /api/translate`).

### Start Frontend
```bash
cd Task-1-LinguaAI/frontend
npm run dev
```
Frontend runs at `http://localhost:5173`.

---

## Supported Language Testing

### Automated Tests
```bash
# Backend tests (14 tests)
cd Task-1-LinguaAI/backend
./venv/bin/pytest -v

# Frontend tests, build & lint
cd Task-1-LinguaAI/frontend
npm test
npm run build
npm run lint
```

### Live Multi-Language Pair Verification
With Ollama (`llama3.2:3b`) and Flask running, test multiple pairs:
```bash
# English -> Spanish
curl -X POST http://localhost:5000/api/translate \
  -H "Content-Type: application/json" \
  -d '{"text":"Hello, how are you?","source_language":"en","target_language":"es"}'

# English -> Tamil
curl -X POST http://localhost:5000/api/translate \
  -H "Content-Type: application/json" \
  -d '{"text":"Good morning","source_language":"en","target_language":"ta"}'

# Auto-detect (German) -> French
curl -X POST http://localhost:5000/api/translate \
  -H "Content-Type: application/json" \
  -d '{"text":"Guten Morgen","source_language":"auto","target_language":"fr"}'
```

---

## Screenshots

> Add captured screenshots to `docs/screenshots/`:
> - `docs/screenshots/translator-light.png` — Translator Workspace (Light Theme)
> - `docs/screenshots/translator-dark.png` — Translator Workspace (Dark Theme)
> - `docs/screenshots/history-favorites.png` — History & Favorites View
> - `docs/screenshots/mobile-view.png` — Mobile Responsive Layout

---

## Deployment

See [DEPLOYMENT.md](./DEPLOYMENT.md) for important notes on hosting local Ollama vs. public cloud deployments (Vercel & Render).
