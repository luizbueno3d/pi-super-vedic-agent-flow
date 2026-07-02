# Super Vedic Astrology — Vercel Deployment Guide

This guide is the practical deployment path for **Super Vedic Astrology**.

## Hard Truth First

**Vercel is a good host for the frontend. It is a bad primary host for this backend.**

Why:
- the frontend is an Expo web app and exports cleanly as static assets
- the backend is FastAPI + AI-heavy reading generation
- long reading requests are a poor fit for serverless time limits
- this project also wants persistent storage and stable secrets handling

**Recommended production shape:**
- **Frontend:** Vercel
- **Backend:** Railway or Render
- **Database:** PostgreSQL (Railway Postgres / Supabase / Neon)

If you try to force the full backend into Vercel, you will burn time and get flaky behavior.

---

## Option A — Recommended: Vercel Frontend + External Backend

### What gets deployed where

- `frontend/` → Vercel
- `backend/` → Railway or Render

### Why this is the right path

- Vercel is excellent for the web UI
- Railway/Render are much better for Python APIs and long-running requests
- easier debugging
- fewer random platform fights

---

## Step 1 — Push the repo to GitHub

If the repo is not already on GitHub:

```bash
cd ~/.hermes/workspace/projects/super-vedic-astrology
git status
git add .
git commit -m "Prepare Super Vedic Astrology for deployment"
git push origin main
```

---

## Step 2 — Deploy the backend first

Do this **before** Vercel, because the frontend needs the backend URL.

### Railway quick setup

1. Go to Railway
2. Create a new project
3. Deploy from GitHub repo
4. Point Railway to the **repo root** or to the backend service configuration you choose
5. Set the start command to:

```bash
python -m uvicorn backend.api.super_vedic_api:app --host 0.0.0.0 --port $PORT
```

### Backend environment variables

Set these in Railway/Render as needed:

#### Required for base operation
- `APP_SESSION_SECRET`
- `DEFAULT_OWNER_EMAIL`
- `PUBLIC_BASE_URL` or `APP_BASE_URL`

#### AI providers
- `OPENROUTER_API_KEY`
- `MIMO_API_KEY`
- optionally `OPENROUTER_BASE_URL`
- optionally `MIMO_BASE_URL`

#### Stripe, if you use payments
- `STRIPE_SECRET_KEY`
- `STRIPE_WEBHOOK_SECRET`

#### Firebase, if you enable auth
- `FIREBASE_API_KEY`
- `FIREBASE_AUTH_DOMAIN`
- `FIREBASE_PROJECT_ID`
- `FIREBASE_STORAGE_BUCKET`
- `FIREBASE_MESSAGING_SENDER_ID`
- `FIREBASE_APP_ID`
- `FIREBASE_CLIENT_EMAIL`
- `FIREBASE_PRIVATE_KEY`
- `FIREBASE_PRIVATE_KEY_ID`
- `FIREBASE_CLIENT_ID`

#### Database note
This repo currently references a local sqlite-style path through:
- `VEDIC_ASTRO_DB_PATH`

That is fine for local development, but **not** what you want for production. Move to PostgreSQL for a real deployment.

### Backend health check
After deploy, verify:

```text
https://YOUR-BACKEND-DOMAIN/api/health
```

Expected response:

```json
{"status":"healthy"}
```

---

## Step 3 — Deploy the frontend to Vercel

### Important repo settings
Use these Vercel settings:

- **Framework Preset:** Other
- **Root Directory:** `frontend`
- **Install Command:** `npm install`
- **Build Command:** `npx expo export --platform web`
- **Output Directory:** `dist`

### Frontend environment variable
Set this in Vercel:

- `EXPO_PUBLIC_API_URL=https://YOUR-BACKEND-DOMAIN`

Example:

```text
EXPO_PUBLIC_API_URL=https://super-vedic-api-production.up.railway.app
```

### Vercel dashboard flow
1. Open Vercel
2. Click **Add New Project**
3. Import the GitHub repository
4. Set **Root Directory** to `frontend`
5. Open **Environment Variables**
6. Add `EXPO_PUBLIC_API_URL`
7. Set build/output settings exactly as above
8. Click **Deploy**

---

## Step 4 — Verify the frontend after Vercel deploy

After Vercel finishes:

1. open the Vercel URL
2. confirm the page loads
3. open browser devtools
4. confirm API requests point to your backend domain, not localhost

Things to check:
- no `localhost:8000`
- no `127.0.0.1`
- no Tailscale URL in frontend requests

---

## Step 5 — Common failure modes

### Problem: frontend loads but API calls fail
Usually this means:
- `EXPO_PUBLIC_API_URL` is missing
- or it still points to localhost
- or backend CORS is blocking the frontend domain

### Problem: backend works locally but not in hosting
Usually this means:
- env vars were not copied
- relative paths break in cloud runtime
- sqlite/local file assumptions are still present

### Problem: reading generation times out
That is exactly why I do **not** recommend Vercel for the backend.

### Problem: blank Vercel page
Check:
- root directory is `frontend`
- build command is `npx expo export --platform web`
- output directory is `dist`

---

## Exact Vercel values to copy

### If using the Vercel UI

**Project setup**
- Root Directory: `frontend`
- Build Command: `npx expo export --platform web`
- Output Directory: `dist`
- Install Command: `npm install`

**Environment variables**
- key: `EXPO_PUBLIC_API_URL`
- value: `https://YOUR-BACKEND-DOMAIN`

---

## CLI alternative

If you prefer Vercel CLI:

```bash
cd ~/.hermes/workspace/projects/super-vedic-astrology/frontend
npm i -g vercel
vercel
```

When prompted:
- link to existing account or login
- confirm project directory is `frontend`
- set env var `EXPO_PUBLIC_API_URL`

Then for production:

```bash
vercel --prod
```

---

## What I recommend you actually do

### Best path
1. deploy backend on Railway
2. copy backend URL
3. deploy frontend on Vercel
4. set `EXPO_PUBLIC_API_URL` in Vercel
5. redeploy frontend
6. test from phone and desktop

### What I do **not** recommend
- full-stack Vercel for this app
- sqlite in production
- keeping API URLs pointed at localhost/Tailscale after deploy

---

## Minimum production checklist

### Frontend
- [ ] repo pushed to GitHub
- [ ] Vercel root dir = `frontend`
- [ ] build command = `npx expo export --platform web`
- [ ] output dir = `dist`
- [ ] `EXPO_PUBLIC_API_URL` set correctly

### Backend
- [ ] backend deployed to Railway/Render
- [ ] `/api/health` works
- [ ] AI env vars added
- [ ] session secret added
- [ ] public base URL added

### Final verification
- [ ] frontend loads on Vercel URL
- [ ] no blank page
- [ ] no localhost API calls
- [ ] reading generation reaches backend
- [ ] follow-up endpoints work

---

## Bottom line

If you want the least painful route:
- **Vercel for frontend**
- **Railway for backend**

That is the grown-up deployment shape for this repo right now.
