# LinguaAI

**CodeAlpha Artificial Intelligence Internship – Task 1: Language Translation Tool**

LinguaAI is a full-stack AI-powered language translation web application built with React, TypeScript, Tailwind CSS, Flask, and the Google Cloud Translation API.

## Tech Stack

### Frontend
- **React 18** + **TypeScript**
- **Vite**
- **Tailwind CSS**
- **Lucide React**
- **Axios**
- **React Router**

### Backend
- **Python 3.11+**
- **Flask**
- **Flask-CORS**
- **Requests**
- **Python-dotenv**
- **Pytest**

### Translation Engine
- **Google Cloud Translation API**

## Project Structure

```text
LinguaAI/
├── frontend/
│   ├── public/
│   ├── src/
│   │   ├── assets/
│   │   ├── components/
│   │   ├── hooks/
│   │   ├── pages/
│   │   ├── services/
│   │   ├── types/
│   │   ├── App.tsx
│   │   ├── index.css
│   │   └── main.tsx
│   ├── .env.example
│   ├── package.json
│   ├── postcss.config.js
│   ├── tailwind.config.js
│   ├── tsconfig.json
│   └── vite.config.ts
├── backend/
│   ├── routes/
│   ├── services/
│   ├── tests/
│   ├── utils/
│   ├── .env.example
│   ├── app.py
│   ├── config.py
│   └── requirements.txt
├── .gitignore
└── README.md
```

## Getting Started

### 1. Backend Setup

```bash
cd backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
# Edit .env and add your GOOGLE_TRANSLATE_API_KEY
python app.py
```

The Flask API runs on `http://localhost:5000` with health check at `GET /api/health`.

### 2. Frontend Setup

```bash
cd frontend
npm install
cp .env.example .env
npm run dev
```

The Vite dev server runs on `http://localhost:5173`.

## Development Scripts

### Frontend (`frontend/package.json`)
- `npm run dev` — Start Vite development server
- `npm run build` — Type-check and build production bundle
- `npm run lint` — Run ESLint
- `npm run preview` — Preview production build

### Backend (`backend/`)
- `python app.py` — Start Flask development server
- `pytest` — Run backend test suite
