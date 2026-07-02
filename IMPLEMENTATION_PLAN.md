# Super Vedic Astrology — Implementation Plan

**Date:** 2026-06-30  
**Author:** Luiz & Hermes  
**Status:** Active  

---

## Vision

A living astrology platform where multiple AI agents collaborate, debate, and refine readings — producing insights that rival a lifetime-experienced Vedic astrologer. Not a one-shot calculator, but a thinking system that gets better with every conversation.

---

## How The System Works

### User Flow

```
1. User enters birth data (date, time, location)
         ↓
2. Calculation engine produces raw chart data
   (planets, houses, dashas, yogas, shadbala, transits, etc.)
         ↓
3. Agent Team Assembles
   (each agent gets the same chart data + a specific role)
         ↓
4. Multi-Round Dialogue
   Agent A: "Here's my reading of the career indicators..."
   Agent B: "I see it differently — the 10th lord in the 6th..."
   Agent C: "Let me add the dasha timing context..."
   Agent D: "The shadbala suggests strength here, but the 
             yogas contradict..."
         ↓
5. Synthesis Agent produces final reading
   (incorporates all perspectives, resolves contradictions)
         ↓
6. User receives comprehensive reading
         ↓
7. User asks follow-up questions
   "How is my health at 65?"
   "What about career in 2028?"
   System re-engages agents with the specific question
```

### The Agent Team

| Agent | Role | What It Does |
|-------|------|--------------|
| **Chart Analyst** | Calculator | Computes all planetary positions, houses, aspects, conjunctions |
| **Dasha Expert** | Timing | Analyzes Vimshottari/Jaimini dashas, sub-periods, transits |
| **Yoga Interpreter** | Patterns | Identifies and weights all yogas, doshas, special combinations |
| **Life Synthesizer** | Story | Combines all data into coherent life narrative |
| **Devil's Advocate** | Critic | Challenges readings, finds weaknesses, asks hard questions |
| **Final Arbiter** | Judge | Weights all perspectives, resolves contradictions, produces final reading |

### Multi-Agent Dialogue Pattern

```
Round 1: Independent Analysis
  Each agent reads the chart data and produces their analysis
  (no cross-talk yet — prevents groupthink)

Round 2: Cross-Review
  Each agent receives other agents' analyses
  They can agree, disagree, add context, or correct errors

Round 3: Synthesis
  Final Arbiter reads all Round 1 + Round 2 outputs
  Produces a comprehensive reading that:
  - Incorporates all valid insights
  - Resolves contradictions with reasoning
  - Flags areas of uncertainty
  - Provides specific timing (dasha-based)

Round 4: Follow-up Ready
  User can ask any question
  System re-engages relevant agents with the specific question
  Context from previous rounds is maintained
```

---

## Architecture

### High-Level

```
┌─────────────────────────────────────────────────┐
│                  FRONTEND                        │
│  Web (Next.js/Expo)  ←→  Mobile (Expo RN)       │
└──────────────────────┬──────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────┐
│                  API LAYER                        │
│  FastAPI / tRPC                                  │
│  Auth (Firebase)  │  Payments (Stripe)           │
└──────────────────────┬──────────────────────────┘
                       │
        ┌──────────────┼──────────────┐
        ▼              ▼              ▼
┌──────────────┐ ┌───────────┐ ┌──────────────┐
│  CHART       │ │  AGENT    │ │  USER        │
│  ENGINE      │ │  ORCH     │ │  DATA        │
│  (Swiss      │ │  (CrewAI  │ │  (Postgres   │
│  Ephemeris)  │ │  + LLMs)  │ │  + Redis)    │
└──────────────┘ └───────────┘ └──────────────┘
```

### Tech Stack

| Layer | Technology | Why |
|-------|-----------|-----|
| **Frontend** | Expo (React Native) | Web + mobile, 75-90% code sharing |
| **API** | FastAPI | Already working, fast, async |
| **Database** | PostgreSQL | Production-grade, replaces SQLite |
| **Cache** | Redis | Agent conversation state, session cache |
| **Auth** | Firebase Auth | Already working, add Google/Apple sign-in |
| **Payments** | Stripe | Already working, keep it |
| **Chart Engine** | Swiss Ephemeris (Python) | Already working, keep it |
| **Agent Framework** | CrewAI | Multi-agent orchestration, dialogue support |
| **LLM Providers** | OpenAI / Anthropic / Groq / Ollama | Already integrated, extend |
| **Deployment** | Railway (API) + Vercel (Web) | Already working |

### Key Files (from existing codebase)

```
super-vedic-astrology/
├── backend/
│   ├── engine/              ← KEEP: All calculation logic
│   │   ├── ephemeris.py     ← Swiss Ephemeris wrapper
│   │   ├── charts.py        ← D1, D9, D10, divisional charts
│   │   ├── dasha.py         ← Vimshottari timing
│   │   ├── yogas.py         ← 50+ yoga detection
│   │   ├── doshas.py        ← Mangal, Kaal, etc.
│   │   ├── shadbala.py      ← Planetary strength
│   │   ├── synastry.py      ← Compatibility
│   │   ├── transits.py      ← Current movements
│   │   └── interpretations.py ← Text interpretations
│   ├── agents/              ← NEW: Multi-agent system
│   │   ├── orchestrator.py  ← Agent team coordination
│   │   ├── chart_analyst.py ← Agent 1: Chart reading
│   │   ├── dasha_expert.py  ← Agent 2: Timing analysis
│   │   ├── yoga_interpreter.py ← Agent 3: Pattern recognition
│   │   ├── life_synthesizer.py ← Agent 4: Story builder
│   │   ├── devils_advocate.py  ← Agent 5: Critical review
│   │   └── final_arbiter.py    ← Agent 6: Final synthesis
│   ├── api/                 ← EXTEND: Add agent endpoints
│   │   └── main.py
│   └── data/                ← MIGRATE: SQLite → PostgreSQL
├── frontend/                ← NEW: Expo app
│   ├── app/                 ← Expo Router pages
│   ├── components/          ← Shared UI
│   └── lib/                 ← API clients, types
└── docs/                    ← This file
```

---

## Phase-by-Phase Plan

### Phase 1: Foundation (Weeks 1-2)
**Goal:** Get the calculation engine running in the new project

1. **Copy calculation engine** — Move `backend/engine/` to new project
2. **Set up PostgreSQL** — Replace SQLite with Postgres
3. **Migrate user data** — Move profiles, orders, readings to Postgres
4. **Set up Expo project** — Initialize with Expo Router
5. **Basic auth** — Firebase login (Google + Apple)
6. **Basic UI** — Birth data entry, chart display

### Phase 2: Agent System (Weeks 3-4)
**Goal:** Build the multi-agent brain

1. **Install CrewAI** — Set up agent framework
2. **Build 6 agents** — Chart Analyst, Dasha Expert, Yoga Interpreter, Life Synthesizer, Devil's Advocate, Final Arbiter
3. **Define agent roles** — System prompts, tools, constraints
4. **Multi-round dialogue** — Independent analysis → Cross-review → Synthesis
5. **Agent conversation state** — Redis for session persistence
6. **Reading generation** — Trigger agent team on birth data

### Phase 3: User Experience (Weeks 5-6)
**Goal:** Make it usable and beautiful

1. **Reading display** — Beautiful, structured reading output
2. **Follow-up questions** — User can ask anything, agents re-engage
3. **Question categories** — Health, career, relationships, spirituality
4. **Reading history** — Save and revisit past readings
5. **PDF export** — Download reading as PDF
6. **Mobile optimization** — Responsive design for all screens

### Phase 4: Production (Weeks 7-8)
**Goal:** Make it real

1. **Stripe integration** — Payment for readings (keep BRL 99.99)
2. **Admin dashboard** — Review orders, users, readings
3. **Rate limiting** — Prevent abuse
4. **Error handling** — Graceful failures
5. **Monitoring** — Logs, metrics, alerts
6. **Testing** — Unit tests, integration tests

### Phase 5: Polish & Launch (Weeks 9-10)
**Goal:** Ship it

1. **Performance optimization** — Fast agent responses
2. **A/B testing** — Different agent configurations
3. **Learning system** — Track which readings users find valuable
4. **SEO** — Landing pages, blog
5. **Documentation** — User guide, API docs
6. **Launch** — Deploy to production

---

## Agent System Design

### System Prompt Template (for each agent)

```
You are [ROLE] in a Vedic astrology reading team.

Your expertise: [SPECIALTY]

You have access to the following chart data:
- Planetary positions (D1, D9, D10)
- House placements
- Dasha periods (current and upcoming)
- Yogas and doshas
- Shadbala (planetary strength)
- Transits

Your job: [SPECIFIC_TASK]

Rules:
1. Be specific — cite exact degrees, nakshatras, dasha periods
2. Be honest — if something is unclear, say so
3. Be helpful — focus on actionable insights
4. Reference other agents — agree or disagree with their findings
```

### Agent Communication Protocol

```python
# Round 1: Independent Analysis
for agent in agent_team:
    agent_analysis = agent.analyze(chart_data)
    store_in_redis(f"round1_{agent.name}", agent_analysis)

# Round 2: Cross-Review
for agent in agent_team:
    other_analyses = get_all_other_analyses(agent.name)
    review = agent.review(chart_data, other_analyses)
    store_in_redis(f"round2_{agent.name}", review)

# Round 3: Synthesis
all_round1 = get_all_round1()
all_round2 = get_all_round2()
final_reading = final_arbiter.synthesize(
    chart_data, all_round1, all_round2
)

# Round 4: Follow-up (user question)
context = get_conversation_history()
answer = relevant_agents.collaborate(
    chart_data, context, user_question
)
```

### Reading Output Structure

```json
{
  "summary": "Overall life theme and key insights",
  "personality": {
    "core_nature": "...",
    "strengths": ["...", "..."],
    "challenges": ["...", "..."]
  },
  "career": {
    "natural_tendencies": "...",
    "best_fields": ["...", "..."],
    "timing": {
      "current_dasha": "Saturn/Venus (2024-2027)",
      "outlook": "..."
    }
  },
  "relationships": {
    "partner_indicators": "...",
    "compatibility_style": "...",
    "timing": "..."
  },
  "health": {
    "constitution": "...",
    "vulnerable_areas": ["...", "..."],
    "prevention": "..."
  },
  "spirituality": {
    "path": "...",
    "practices": "...",
    "timing": "..."
  },
  "agent_dialogue": [
    {"agent": "Chart Analyst", "insight": "..."},
    {"agent": "Dasha Expert", "insight": "..."},
    {"agent": "Devil's Advocate", "challenge": "..."},
    {"agent": "Final Arbiter", "resolution": "..."}
  ],
  "uncertainty_areas": ["...", "..."],
  "follow_up_questions": ["...", "..."]
}
```

---

## Open Questions

1. **Mint Agents Integration** — Once Luiz shares the code, we can integrate the multi-agent dialogue pattern
2. **Learning System** — How do we track which readings users find valuable? Feedback loop?
3. **Agent Model Selection** — Which LLM for each agent? (Claude for reasoning, GPT for creativity, local for speed?)
4. **Reading Depth** — Quick reading (30s) vs. Deep reading (5min)? User choice?
5. **Multi-Language** — Support PT-BR from day one?

---

## Success Metrics

- **Reading Quality** — User satisfaction scores
- **Agent Collaboration** — Do agents actually improve each other's readings?
- **Follow-up Engagement** — Do users ask more questions?
- **Conversion** — Free preview → paid reading
- **Performance** — Reading generation < 30 seconds
- **Accuracy** — Agents agree on major life themes

---

## Next Steps

1. ✅ Copy existing calculation engine
2. ⏳ Set up Expo project structure
3. ⏳ Install CrewAI and build agent prototypes
4. ⏳ Build basic reading generation (single agent first)
5. ⏳ Add multi-agent dialogue
6. ⏳ Get Mint Agents code from Luiz and integrate pattern
