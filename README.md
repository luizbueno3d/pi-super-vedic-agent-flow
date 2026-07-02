# 🌟 Pi Super Vedic Agent Flow

AI-powered Vedic astrology platform with multi-agent dialogue system.

## 🚀 What Is This?

A living astrology platform where **6 specialized AI agents** collaborate, debate, and refine readings — producing insights that rival a lifetime-experienced Vedic astrologer.

## 🤖 The Agent Team

| Agent | Role | What It Does |
|-------|------|--------------|
| **Chart Analyst** | Calculator | Reads planetary positions, houses, aspects |
| **Dasha Expert** | Timing | Analyzes Vimshottari/Jaimini dashas |
| **Yoga Interpreter** | Patterns | Identifies planetary combinations |
| **Life Synthesizer** | Story | Weaves data into life narrative |
| **Devil's Advocate** | Critic | Challenges readings, finds weaknesses |
| **Final Arbiter** | Judge | Synthesizes everything into final reading |

## 🔄 How It Works

```
Round 1: Independent Analysis (prevents groupthink)
Round 2: Cross-Review (agents validate each other)
Round 3: Synthesis (Final Arbiter produces reading)
Round 4: Follow-up (user questions, agents re-engage)
```

## 🛠️ Tech Stack

- **Frontend:** Expo (React Native) — Web + Mobile
- **Backend:** FastAPI (Python)
- **AI:** OpenRouter (Free models: Nemotron 3 Ultra, Llama 3.3, Qwen3)
- **Database:** PostgreSQL
- **Calculation Engine:** Swiss Ephemeris

## 📦 Project Structure

```
super-vedic-astrology/
├── frontend/           # Expo React Native app
│   ├── app/(tabs)/     # Birth data entry & chart display
│   └── lib/api.ts      # API client
├── backend/
│   ├── agents/         # Multi-agent system
│   │   ├── chart_analyst.py
│   │   ├── dasha_expert.py
│   │   ├── yoga_interpreter.py
│   │   ├── life_synthesizer.py
│   │   ├── devils_advocate.py
│   │   └── final_arbiter.py
│   ├── api/            # FastAPI endpoints
│   ├── engine/         # Swiss Ephemeris calculations
│   └── data/           # PostgreSQL schema
└── docs/               # Documentation
```

## 🏃 Quick Start

### Backend
```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m uvicorn backend.api.super_vedic_api:app --reload
```

### Frontend
```bash
cd frontend
npm install
npm start
```

### Database
```bash
createdb super_vedic_astrology
psql super_vedic_astrology < backend/data/schema.sql
```

## 🌐 API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/` | API info |
| GET | `/api/health` | Health check |
| POST | `/api/chart` | Generate Vedic chart |
| POST | `/api/reading` | Generate AI reading |
| POST | `/api/reading/{id}/followup` | Follow-up questions |
| GET | `/api/agents` | List all agents |

## 🤖 Free Models Used

- **NVIDIA Nemotron 3 Ultra** (550B MoE, 1M context)
- **Meta Llama 3.3 70B Instruct**
- **Qwen3 Next 80B A3B Instruct**

All via OpenRouter free tier!

## 📋 TODO

- [ ] Firebase Auth integration
- [ ] Redis session caching
- [ ] Mint Agents integration
- [ ] Reading history & PDF export
- [ ] Admin dashboard
- [ ] Learning system (user feedback loop)

## 📄 License

Private — © Luiz Bueno

## 🔗 Links

- [GitHub](https://github.com/luizbueno3d/pi-super-vedic-agent-flow)
- [OpenRouter](https://openrouter.ai)
