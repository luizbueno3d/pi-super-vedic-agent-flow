# 🌟 Pi Super Vedic Agent Flow

AI-powered Vedic astrology platform with multi-agent dialogue system.

## 🚀 What Is This?

A living astrology platform where **6 specialized AI agents** collaborate, debate, and refine readings — producing insights that rival a lifetime-experienced Vedic astrologer.

## ⚡ Quick Start (One Command)

```bash
git clone https://github.com/luizbueno3d/pi-super-vedic-agent-flow
cd pi-super-vedic-agent-flow
cp .env.example .env  # Add your OpenRouter API key
docker compose up
```

**That's it.** Open http://localhost:3000 in your browser.

> **First time?** You need [Docker Desktop](https://www.docker.com/products/docker-desktop/) installed (free).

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

## 📦 What Gets Spun Up

```
┌─────────────────────────────────────────┐
│  docker compose up                      │
├─────────────────────────────────────────┤
│  PostgreSQL  →  localhost:5432          │
│  Backend     →  localhost:8000          │
│  Frontend    →  localhost:3000          │
└─────────────────────────────────────────┘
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
