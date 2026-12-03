# LinguaAI — AI-Powered Language Translation Web Application

## CodeAlpha Internship Information

- **Program:** CodeAlpha Artificial Intelligence Internship
- **Task:** Task 1 — Language Translation Tool
- **Project Name:** LinguaAI
- **Repository:** [Mahaveera-prakash-K/Code-Alpha-Ai-project](https://github.com/Mahaveera-prakash-K/Code-Alpha-Ai-project)

---

## Project Overview

**LinguaAI** is a full-stack, AI-powered language translation web application built with React, TypeScript, Tailwind CSS, Python Flask, and the Google Cloud Translation API. It provides an intuitive SaaS-style workspace for translating text across dozens of languages with automatic source language detection, browser-based text-to-speech playback, local translation history, favorite translations, and TXT export.

---

## Problem Statement

Manual language translation across global teams, students, and content creators is slow, fragmented across tools, and often lacks quick audio pronunciation, reusable history, or clean export workflows. Users need a fast, accessible web interface backed by a secure, production-ready translation API that never exposes provider credentials in the browser.

---

## Project Objectives

1. Build a responsive, accessible React + TypeScript translation workspace with light and dark themes.
2. Develop a modular Python Flask REST API that securely integrates with the Google Cloud Translation API v2.
3. Support automatic source language detection, explicit language pair selection, and one-click language swapping.
4. Provide productivity features including Text-to-Speech (TTS), clipboard copy, TXT download, translation history, favorites, recent language pairs, and keyboard shortcuts.
5. Enforce input validation, request size limits, restricted CORS origins, and comprehensive automated testing.
6. Prepare production deployment configurations for **Vercel** (frontend) and **Render** (backend).

---

## Features

- **Real-Time AI Translation:** Powered by Google Cloud Translation API v2 via a secure Flask backend.
- **Automatic Language Detection:** Leave source language on `Auto Detect` and view the detected language badge.
- **Supported Languages Endpoint:** Dynamically fetches supported languages from `GET /api/languages` with curated fallback.
- **Language Swapping:** One-click swap of source/target languages and text (`Ctrl/Cmd + Shift + S`).
- **Text-to-Speech (TTS):** Listen to both original and translated text using the browser `SpeechSynthesis` API with play/stop controls.
- **Translation History & Favorites:** Stored locally in `localStorage` with search, reuse in translator, individual delete, clear all, and dedicated Favorites tab.
- **Download as TXT & Copy:** Export formatted `.txt` translation files or copy output to clipboard with toast notifications.
- **Recent Language Pairs & Popular Suggestions:** Quick-select chips for popular target languages and recently used pairs.
- **Keyboard Shortcuts:** `Ctrl/Cmd + Enter` (Translate), `Ctrl/Cmd + Shift + S` (Swap), `Ctrl/Cmd + Shift + X` (Clear).
- **Light & Dark Themes:** Persistent theme switcher respecting system preferences.
- **Mobile-Responsive UI:** Adaptive layout and mobile navigation drawer.

---

## Technology Stack

### Frontend
- **React 18** + **TypeScript**
- **Vite** (build tool & dev server)
- **Tailwind CSS** (utility-first styling & dark mode)
- **React Router** (`BrowserRouter` multi-page navigation)
- **Axios** (centralized HTTP client)
- **Lucide React** (icons)
- **Vitest** + **React Testing Library** (unit & UI testing)

### Backend
- **Python 3.11+** (tested on Python 3.12)
- **Flask** + **Flask-CORS**
- **Requests** (Google Cloud Translation API HTTP client)
- **Python-dotenv** (environment variable loading)
- **Gunicorn** (production WSGI server)
- **Pytest** (backend test suite)

### Translation Provider
- **Google Cloud Translation API v2**

---

## System Architecture

```text
┌─────────────────────────┐       HTTPS / JSON        ┌──────────────────────────┐
│     React Frontend      │ ────────────────────────▶ │    Flask REST Backend    │
│  (Vite + TypeScript +   │                           │  (Gunicorn + Blueprints  │
│   Tailwind + Axios)     │ ◀──────────────────────── │   + CORS + Validators)   │
└─────────────────────────┘                           └─────────────┬────────────┘
                                                                    │
                                                      HTTPS + API Key (Server-side)
                                                                    │
                                                                    ▼
                                                      ┌──────────────────────────┐
                                                      │ Google Cloud Translation │
                                                      │          API v2          │
                                                      └──────────────────────────┘
```

---

## Frontend Architecture

- `src/services/api.ts` — Centralized Axios instance configured via `VITE_API_BASE_URL`, request cancellation detection, and normalized error extraction.
- `src/services/translationService.ts` — Typed API calls (`checkBackendHealth`, `getSupportedLanguages`, `translateText`) with `AbortSignal` support.
- `src/types/translation.ts` & `src/types/index.ts` — Strict TypeScript interfaces for requests, responses, history, and UI state.
- `src/hooks/` — Custom hooks for `useTheme`, `useTranslationHistory`, `useFavorites`, `useRecentLanguagePairs`, `useSpeech`, `useHealthCheck`, and `useToast`.
- `src/components/` — Reusable UI components (`Navbar`, `TranslatorWorkspace`, `LanguageSelector`, `TextInputPanel`, `TranslationOutput`, `TranslationHistory`, `ThemeToggle`, `ToastContainer`, `Footer`).
- `src/pages/` — Route views (`Home`, `History`, `About`, `Help`).

---

## Backend Architecture

- `app.py` — Flask application factory (`create_app`), structured logging setup, `Flask-CORS` configuration, blueprint registration, and JSON error handlers (`400`, `404`, `405`, `413`, `500`).
- `config.py` — Environment-driven `Config` class enforcing `DEBUG=False` in production, restricted `CORS_ORIGINS`, timeouts, and `MAX_CONTENT_LENGTH` (64 KB).
- `routes/health.py` & `routes/translation.py` — Modular Flask blueprints for `/api/health`, `/api/languages`, and `/api/translate`.
- `services/translation_service.py` — `TranslationService` encapsulating Google Cloud Translation API v2 calls and mapping auth, quota, language, timeout, and network errors to safe domain exceptions.
- `utils/validators.py` & `utils/responses.py` — Payload validation, BCP-47/ISO language code checks, and standardized JSON responses.

---

## Translation API Integration

- The backend communicates with `https://translation.googleapis.com/language/translate/v2` using `GOOGLE_TRANSLATE_API_KEY` stored strictly on the server.
- When `source_language` is `"auto"`, the `source` field is omitted from the Google API request so Google automatically detects the source language and returns `detectedSourceLanguage`.
- HTML entities returned by the provider are unescaped (`html.unescape`) and `format="text"` is enforced.
- API keys are never logged or returned in error responses.

---

## Folder Structure

```text
LinguaAI/
├── frontend/
│   ├── public/
│   ├── src/
│   │   ├── assets/
│   │   ├── components/
│   │   ├── context/
│   │   ├── data/
│   │   ├── hooks/
│   │   ├── pages/
│   │   ├── services/
│   │   ├── test/
│   │   ├── types/
│   │   ├── utils/
│   │   ├── App.tsx
│   │   ├── index.css
│   │   └── main.tsx
│   ├── .env.example
│   ├── .env.production.example
│   ├── package.json
│   ├── tailwind.config.js
│   ├── tsconfig.json
│   ├── vercel.json
│   ├── vite.config.ts
│   └── vitest.config.ts
├── backend/
│   ├── routes/
│   │   ├── __init__.py
│   │   ├── health.py
│   │   └── translation.py
│   ├── services/
│   │   ├── __init__.py
│   │   └── translation_service.py
│   ├── tests/
│   │   ├── __init__.py
│   │   ├── test_health.py
│   │   └── test_translation.py
│   ├── utils/
│   │   ├── __init__.py
│   │   ├── responses.py
│   │   └── validators.py
│   ├── .env.example
│   ├── .env.production.example
│   ├── Procfile
│   ├── app.py
│   ├── config.py
│   ├── gunicorn.conf.py
│   └── requirements.txt
├── .gitignore
├── DEPLOYMENT.md
├── README.md
└── render.yaml
```

---

## Installation Requirements

- **Node.js** 18+ and **npm** 9+
- **Python** 3.11+ and **pip** / **venv**
- **Git**
- A **Google Cloud Translation API** key

---

## Ubuntu Installation Instructions

```bash
# 1. Clone the repository
git clone https://github.com/Mahaveera-prakash-K/Code-Alpha-Ai-project.git
cd Code-Alpha-Ai-project

# 2. Backend setup
cd backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# 3. Frontend setup
cd ../frontend
npm install
```

---

## Environment Configuration

### Backend (`backend/.env`)
Copy `backend/.env.example` to `backend/.env`:
```env
FLASK_ENV=development
FLASK_DEBUG=1
PORT=5000
FRONTEND_URL=http://localhost:5173
GOOGLE_TRANSLATE_API_KEY=your_google_cloud_translation_api_key_here
REQUEST_TIMEOUT=10
MAX_TEXT_LENGTH=5000
```

### Frontend (`frontend/.env`)
Copy `frontend/.env.example` to `frontend/.env`:
```env
VITE_API_BASE_URL=http://localhost:5000
VITE_APP_NAME=LinguaAI
```

---

## Backend Startup Instructions

```bash
cd backend
source venv/bin/activate
python app.py
```
The Flask development server runs at `http://localhost:5000`.
For production with Gunicorn:
```bash
gunicorn --config gunicorn.conf.py app:app
```

---

## Frontend Startup Instructions

```bash
cd frontend
npm run dev
```
The Vite development server runs at `http://localhost:5173`.

---

## API Endpoint Documentation

### `GET /api/health`
Returns backend health and Google Translation API configuration status.
```json
{
  "success": true,
  "message": "LinguaAI backend running",
  "data": {
    "status": "ok",
    "service": "LinguaAI Backend",
    "version": "0.1.0",
    "translation_api_configured": true
  }
}
```

### `GET /api/languages`
Retrieves supported languages from Google Cloud Translation API (`?target=en`).
```json
{
  "success": true,
  "message": "Supported languages retrieved successfully",
  "data": [
    { "code": "en", "name": "English" },
    { "code": "ta", "name": "Tamil" }
  ]
}
```

### `POST /api/translate`
Translates text between languages (supports `"source_language": "auto"`).
**Request:**
```json
{
  "text": "Hello, how are you?",
  "source_language": "en",
  "target_language": "ta"
}
```
**Response (`200 OK`):**
```json
{
  "success": true,
  "message": "Translation successful",
  "original_text": "Hello, how are you?",
  "translated_text": "வணக்கம், நீங்கள் எப்படி இருக்கிறீர்கள்?",
  "source_language": "en",
  "target_language": "ta"
}
```

---

## Testing Instructions

### Backend Tests (Pytest)
```bash
cd backend
./venv/bin/pytest -v
```
Covers 17 tests across `/api/health`, `/api/languages`, `/api/translate` (`en->ta`, `ta->en`, `en->hi`, `auto`), input validation, payload size limits (`413`), auth (`401`), quota (`429`), timeout (`504`), and network failures (`502`).

### Frontend Tests, Build & Lint
```bash
cd frontend
npm test          # Vitest + React Testing Library (7 test suites)
npm run build     # TypeScript check + Vite production build
npm run lint      # ESLint check
```

---

## Screenshots

> Add captured UI screenshots to `docs/screenshots/` before final submission:
> - `docs/screenshots/translator-light.png` — Translator Workspace (Light Theme)
> - `docs/screenshots/translator-dark.png` — Translator Workspace (Dark Theme)
> - `docs/screenshots/history-favorites.png` — Translation History & Favorites
> - `docs/screenshots/mobile-view.png` — Mobile Responsive Layout

---

## Deployment Instructions

See [DEPLOYMENT.md](./DEPLOYMENT.md) for complete step-by-step instructions on deploying the frontend to **Vercel** and the backend to **Render** using `frontend/vercel.json`, `render.yaml`, `backend/Procfile`, and `backend/gunicorn.conf.py`.

---

## Limitations

- Requires an active Google Cloud Translation API key and internet access for live translations.
- Browser Text-to-Speech (`SpeechSynthesis`) voice availability depends on the user's OS and browser.
- Translation history, favorites, and recent language pairs are stored per-browser in `localStorage` (not synced across devices).

---

## Future Enhancements

- User accounts and cloud-synced translation history/favorites.
- Document translation (PDF/DOCX upload and export).
- Speech-to-text microphone input for live voice translation.
- Rate limiting and response caching on the Flask backend.
