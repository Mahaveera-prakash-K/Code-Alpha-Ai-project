# LinguaAI Production Deployment Guide

This guide covers deploying the **LinguaAI** frontend to **Vercel** and the Flask backend to **Render**.

---

## 1. Creating a Vercel Project (Frontend)

1. Sign in to [Vercel](https://vercel.com/) and click **Add New… → Project**.
2. Choose **Import Git Repository**.

## 2. Connecting the GitHub Repository

1. Authorize Vercel to access your GitHub account.
2. Select `Mahaveera-prakash-K/Code-Alpha-Ai-project`.

## 3. Setting the Frontend Root Directory

1. In the Vercel **Configure Project** screen, set **Root Directory** to `frontend` (or `Task-1-Language-Translation/frontend` depending on your repository root).
2. Confirm the build settings (also defined in `frontend/vercel.json`):
   - **Framework Preset:** `Vite`
   - **Build Command:** `npm run build`
   - **Output Directory:** `dist`
3. `frontend/vercel.json` includes SPA rewrites so client-side routes (`/history`, `/about`, `/help`) work on direct refresh.

## 4. Creating a Render Web Service (Backend)

1. Sign in to [Render](https://render.com/) and click **New → Web Service** (or **New → Blueprint** using `render.yaml`).
2. Connect the same GitHub repository (`Mahaveera-prakash-K/Code-Alpha-Ai-project`).

## 5. Setting the Backend Root Directory

1. Set **Root Directory** to `backend` (or `Task-1-Language-Translation/backend`).
2. Configure the runtime and commands:
   - **Runtime:** `Python 3`
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `gunicorn --config gunicorn.conf.py app:app`
   - **Health Check Path:** `/api/health`

## 6. Configuring Environment Variables

### Render (Backend)
Set these in **Render Dashboard → Environment**:

| Variable | Value |
|---|---|
| `FLASK_ENV` | `production` |
| `FLASK_DEBUG` | `0` |
| `GOOGLE_TRANSLATE_API_KEY` | `<your-google-cloud-translation-api-key>` |
| `FRONTEND_URL` | `https://<your-vercel-domain>.vercel.app` |
| `REQUEST_TIMEOUT` | `10` |
| `MAX_TEXT_LENGTH` | `5000` |

> Never commit `.env` files or expose `GOOGLE_TRANSLATE_API_KEY` in frontend code.

### Vercel (Frontend)
Set these in **Vercel Dashboard → Settings → Environment Variables**:

| Variable | Value |
|---|---|
| `VITE_API_BASE_URL` | `https://<your-render-service>.onrender.com` |
| `VITE_APP_NAME` | `LinguaAI` |

## 7. Connecting Frontend and Backend URLs

1. Deploy the Render backend first and copy its public HTTPS URL (e.g., `https://linguaai-backend.onrender.com`).
2. Set `VITE_API_BASE_URL` in Vercel to that Render URL and redeploy the frontend.
3. Copy your Vercel production URL (e.g., `https://linguaai.vercel.app`) and set `FRONTEND_URL` (and `CORS_ORIGINS` if multiple domains are needed) on Render so Flask-CORS allows requests from Vercel.

## 8. Configuring Google Cloud Translation API

1. Open [Google Cloud Console](https://console.cloud.google.com/).
2. Select or create a project and enable the **Cloud Translation API**.
3. Go to **APIs & Services → Credentials → Create Credentials → API Key**.
4. Restrict the API key to **Cloud Translation API** and copy it into Render's `GOOGLE_TRANSLATE_API_KEY` environment variable.

## 9. Testing the Live Application

1. Verify backend health:
   ```bash
   curl https://<your-render-service>.onrender.com/api/health
   ```
   Confirm `"success": true` and `"translation_api_configured": true`.
2. Open your Vercel URL in a browser:
   - Check `/about` to confirm **Live System Status** shows the backend online.
   - Test **Auto Detect**, language swapping, **Text-to-Speech**, **Copy**, **TXT Download**, **Favorites**, and **History**.
   - Refresh `/history` and `/help` directly to verify Vercel SPA routing.

## 10. Troubleshooting Common Deployment Issues

- **CORS errors in browser console:** Ensure `FRONTEND_URL` on Render matches the exact Vercel URL (including `https://`, without a trailing slash).
- **404 on page refresh in Vercel:** Confirm `frontend/vercel.json` is present and Vercel **Root Directory** is set to `frontend`.
- **503 `Google Translation API key is not configured`:** Verify `GOOGLE_TRANSLATE_API_KEY` is set in Render's Environment Variables and redeploy.
- **401 / 403 from Google Translation API:** Confirm Cloud Translation API is enabled in Google Cloud Console and key restrictions allow the API.
- **Cold-start delay on Render Free tier:** The first request after inactivity may take 30–50 seconds while the container wakes up.
