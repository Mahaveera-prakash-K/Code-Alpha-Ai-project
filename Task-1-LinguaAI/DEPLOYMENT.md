# LinguaAI Deployment Guide

## Important Note About Local Ollama

LinguaAI uses **local Ollama** (`http://localhost:11434` with `llama3.2:3b`) for translation inference.

**Local Ollama running on your personal computer is NOT directly accessible to a public cloud deployment** (such as Render or Vercel). If you deploy the Flask backend to a public cloud provider while `OLLAMA_URL` points to `http://localhost:11434`, the cloud server will fail to connect because `localhost` refers to the cloud container itself, not your local machine.

---

## Requirements for Securely Hosting Backend and Ollama

To run LinguaAI in a public production environment:

1. **Host Ollama on a Dedicated Server / GPU Instance:**
   - Run Ollama on a cloud VM/VPS (e.g., AWS EC2, DigitalOcean, GCP, or a container host with sufficient RAM/VRAM — `llama3.2:3b` requires ~4 GB+ RAM).
   - Pull the model on that host: `ollama pull llama3.2:3b`.
2. **Secure the Ollama Endpoint:**
   - **Never expose Ollama port `11434` directly to the public internet without authentication.**
   - Place Ollama behind a private VPC network (so only your Flask backend can reach it) OR behind an HTTPS reverse proxy (Nginx/Caddy) with mutual TLS or bearer-token/firewall IP allowlisting.
3. **Configure Backend Environment Variables:**
   - Set `OLLAMA_URL` to your private or secured Ollama HTTPS URL.
   - Set `OLLAMA_MODEL=llama3.2:3b`.
   - Set `FLASK_ENV=production`, `FLASK_DEBUG=0`, and `FRONTEND_URL=https://<your-vercel-domain>.vercel.app`.
   - Run Flask with **Gunicorn**: `gunicorn --config gunicorn.conf.py app:app`.

---

## Deploying Frontend (Vercel)

1. Connect `Mahaveera-prakash-K/Code-Alpha-Ai-project` in Vercel.
2. Set **Root Directory** to `Task-1-LinguaAI/frontend`.
3. Set `VITE_API_BASE_URL` to your deployed backend HTTPS URL.
4. `vercel.json` handles Vite builds and SPA route rewrites.

## Deploying Backend (Render)

1. Connect the repository in Render and set **Root Directory** to `Task-1-LinguaAI/backend`.
2. **Build Command:** `pip install -r requirements.txt`
3. **Start Command:** `gunicorn --config gunicorn.conf.py app:app`
4. **Health Check Path:** `/api/health`
5. Set `OLLAMA_URL` to your hosted, secured Ollama instance (not `http://localhost:11434`).
