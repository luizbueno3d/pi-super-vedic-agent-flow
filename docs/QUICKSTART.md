# Super Vedic Astrology - Quick Start Guide

## Phase 1 Complete! ✅

Here's what we've built:

### Frontend (Expo + React Native)
- **Location:** `frontend/`
- **Tech:** Expo 57, React Native, Expo Router, TypeScript
- **Screens:**
  - `app/(tabs)/index.tsx` — Birth data entry form
  - `app/(tabs)/two.tsx` — Chart display with planetary positions
- **API Client:** `lib/api.ts` — Axios client for backend communication

### Backend (FastAPI)
- **Location:** `backend/api/super_vedic_api.py`
- **Tech:** FastAPI, Python 3.11
- **Endpoints:**
  - `GET /` — API info
  - `GET /api/health` — Health check
  - `POST /api/chart` — Generate Vedic chart
  - `POST /api/reading` — Generate AI reading
  - `POST /api/reading/{id}/followup` — Follow-up questions

### Database (PostgreSQL)
- **Schema:** `backend/data/schema.sql`
- **Tables:**
  - `users` — Firebase Auth integration
  - `birth_profiles` — Birth data storage
  - `chart_calculations` — Cached chart calculations
  - `dasha_periods` — Vimshottari timing
  - `yoga_detections` — Yoga patterns
  - `dosha_detections` — Dosha analysis
  - `readings` — AI-generated readings
  - `followup_questions` — User Q&A
  - `orders` — Payment tracking
  - `reading_products` — Product catalog
  - `agent_conversations` — Multi-agent dialogue logs
  - `reading_feedback` — User feedback for learning

---

## How to Run

### 1. Backend API

```bash
cd backend

# Create virtual environment
python3 -m venv .venv
source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Run the API
python -m uvicorn backend.api.super_vedic_api:app --reload --port 8000
```

API will be available at: `http://localhost:8000`

### 2. Frontend (Expo)

```bash
cd frontend

# Install dependencies
npm install

# Start Expo
npm start

# Or specific platform
npm run ios
npm run android
npm run web
```

### 3. Database (PostgreSQL)

```bash
# Create database
createdb super_vedic_astrology

# Run schema
psql super_vedic_astrology < backend/data/schema.sql
```

---

## Current Status

### ✅ Done
- [x] Expo project with TypeScript
- [x] Birth data entry UI
- [x] Chart display UI
- [x] Backend API structure
- [x] PostgreSQL schema
- [x] Calculation engine (copied from vedic-astro)

### 🔄 In Progress
- [ ] Firebase Auth integration
- [ ] Multi-agent system (Phase 2)

### 📋 Next Steps
- [ ] Connect frontend to backend
- [ ] Add Zustand state management
- [ ] Build agent orchestration system
- [ ] Add CrewAI integration
- [ ] Implement multi-round dialogue

---

## Project Structure

```
super-vedic-astrology/
├── frontend/                    # Expo React Native app
│   ├── app/                     # Expo Router pages
│   │   ├── (tabs)/
│   │   │   ├── index.tsx       # Birth data entry
│   │   │   └── two.tsx         # Chart display
│   │   └── _layout.tsx         # Root layout
│   ├── lib/
│   │   └── api.ts              # API client
│   ├── components/             # Shared UI components
│   └── package.json
├── backend/
│   ├── api/
│   │   ├── main.py             # Original FastAPI app
│   │   └── super_vedic_api.py  # New API (Phase 1)
│   ├── engine/                 # Calculation engine
│   │   ├── ephemeris.py        # Swiss Ephemeris wrapper
│   │   ├── charts.py           # Chart calculations
│   │   ├── dasha.py            # Dasha timing
│   │   ├── yogas.py            # Yoga detection
│   │   ├── doshas.py           # Dosha analysis
│   │   └── shadbala.py         # Planetary strength
│   ├── data/
│   │   └── schema.sql          # PostgreSQL schema
│   └── requirements.txt
├── docs/
│   ├── IMPLEMENTATION_PLAN.md  # Full plan
│   └── QUICKSTART.md           # This file
└── README.md
```

---

## Environment Variables

Create `.env` file in backend:

```env
# Database
DATABASE_URL=postgresql://user:password@localhost:5432/super_vedic_astrology

# Firebase
FIREBASE_PROJECT_ID=your-project-id
FIREBASE_PRIVATE_KEY=your-private-key
FIREBASE_CLIENT_EMAIL=your-client-email

# Stripe
STRIPE_SECRET_KEY=sk_test_...
STRIPE_WEBHOOK_SECRET=whsec_...

# AI Providers
OPENAI_API_KEY=sk-...
ANTHROPIC_API_KEY=sk-ant-...

# App
APP_BASE_URL=http://localhost:8000
```

---

## Next: Phase 2 - Agent System

The next phase builds the multi-agent brain:

1. **Install CrewAI** — `pip install crewai`
2. **Build 6 agents** — Chart Analyst, Dasha Expert, etc.
3. **Multi-round dialogue** — Independent → Cross-review → Synthesis
4. **Redis for state** — Cache agent conversations
5. **Follow-up system** — User Q&A with agent re-engagement

Ready to start Phase 2? Just say the word! 🚀
