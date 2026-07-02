# Pi-Agentic ↔ Vedic Engine Interface

## Recommendation in one line

**Do not make Pi call 5 different astrology endpoints.**

The easiest and best interface is:
- keep using the existing deterministic engine
- add **one internal aggregator function** or **one API endpoint**
- return one normalized **chart context JSON** object for Pi

---

## Best integration shape

### Phase 1 — easiest now
Use an **internal Python function** inside the current backend.

Recommended function name:
```python
build_pi_chart_context(chart, as_of=None) -> dict
```

Recommended call chain:
```python
chart = calculate_chart(...)
pi_context = build_pi_chart_context(chart, as_of=None)
# Pi router consumes pi_context
```

Why this is best now:
- no extra service to maintain
- no auth/network overhead
- no duplicated serialization logic in multiple places
- Pi stays inside the same backend pipeline

### Phase 2 — optional externalization later
Expose the same payload through a dedicated endpoint:
```http
POST /pi/chart-context
GET /pi/chart-context/{profile_id}
```

That way the contract stays the same whether Pi is in-process or later split into its own repo/service.

---

## Existing engine pieces you already have

Current backend already exposes or computes most of what Pi needs:
- `calculate_chart(...)`
- `/chart`
- `/chart/{profile_id}`
- `/vargas/{profile_id}`
- `/dasha/{profile_id}`
- `/transits/{profile_id}`
- yogas, doshas, KP, bhavat-bhavam, Jaimini, synthesis helpers

So the real job is **not inventing the math**.
The real job is building a **stable normalized Pi payload**.

---

## Proposed normalized chart context JSON

```json
{
  "meta": {
    "schema_version": "pi-vedic-context/v1",
    "generated_at": "2026-07-01T21:00:00Z",
    "calculation_mode": "deterministic",
    "ayanamsa": {
      "name": "Lahiri",
      "value": 24.123456
    },
    "source": {
      "engine": "super-vedic-backend",
      "profile_id": 123,
      "as_of": "2026-07-01"
    }
  },
  "birth_data": {
    "name": "Luiz",
    "date": "1990-01-01",
    "time": "12:34",
    "place": "Sao Paulo, Brazil",
    "latitude": -23.5505,
    "longitude": -46.6333,
    "tz_offset": -3.0,
    "time_confidence": "exact"
  },
  "natal": {
    "ascendant": {},
    "planets": {},
    "houses": {},
    "house_rulerships": {},
    "aspects": [],
    "conjunctions": [],
    "yogas": [],
    "doshas": [],
    "strength": {
      "shadbala": {},
      "ashtakavarga": {}
    },
    "special_systems": {
      "kp": {},
      "jaimini": {},
      "bhavat_bhavam": {}
    }
  },
  "divisional_charts": {
    "D1": {},
    "D9": {},
    "D10": {},
    "D7": {},
    "D12": {},
    "D60": {}
  },
  "timing": {
    "vimshottari": {
      "starting_dasha": "Moon",
      "current": {
        "mahadasha": {},
        "antardasha": {},
        "pratyantardasha": {}
      },
      "timeline": []
    },
    "transits": {},
    "transit_reading": []
  },
  "router_hints": {
    "dominant_topics": [],
    "active_planets": [],
    "active_houses": [],
    "priority_skill_tags": [],
    "warnings": []
  }
}
```

---

## What Pi should call

## Preferred internal interface

```python
def build_pi_chart_context_from_birth(data: BirthData, as_of: date | None = None) -> dict:
    chart = _chart_from_birth(data)
    return build_pi_chart_context(chart, as_of=as_of)
```

```python
def build_pi_chart_context_from_profile(profile_id: int, owner_email: str, as_of: date | None = None) -> dict:
    chart = _chart_from_profile(profile_id, owner_email)
    return build_pi_chart_context(chart, as_of=as_of)
```

## Optional API shape

### 1. Build from raw birth data
```http
POST /pi/chart-context
```

Request body:
```json
{
  "name": "Luiz",
  "year": 1990,
  "month": 1,
  "day": 1,
  "hour": 12,
  "minute": 34,
  "latitude": -23.5505,
  "longitude": -46.6333,
  "place": "Sao Paulo, Brazil",
  "tz_offset": -3.0,
  "as_of": "2026-07-01"
}
```

### 2. Build from saved profile
```http
GET /pi/chart-context/{profile_id}?as_of=2026-07-01
```

---

## What fields the skill router needs first

Pi does **not** need the whole universe on the first routing pass.

The router should start with a smaller high-signal slice:

### Tier 1: mandatory routing fields
These are enough to decide which skill families to load.

```json
{
  "question_type": "career | relationship | timing | remedies | compatibility | general",
  "ascendant": {
    "rashi": "...",
    "nakshatra": "...",
    "pada": 1
  },
  "active_dasha": {
    "mahadasha_lord": "...",
    "antardasha_lord": "...",
    "pratyantardasha_lord": "..."
  },
  "focus_planets": {
    "Sun": {"house": 10, "rashi": "...", "nakshatra": "...", "retrograde": false},
    "Moon": {"house": 4, "rashi": "...", "nakshatra": "...", "retrograde": false},
    "Saturn": {"house": 7, "rashi": "...", "nakshatra": "...", "retrograde": true}
  },
  "house_rulerships": {
    "Saturn": [1, 2]
  },
  "relevant_yogas": ["..."],
  "relevant_doshas": ["..."],
  "relevant_vargas": {
    "D9": {},
    "D10": {}
  },
  "transit_focus": {
    "Saturn": {"house": 8, "rashi": "..."},
    "Jupiter": {"house": 11, "rashi": "..."}
  }
}
```

### Tier 2: expansion fields
Load these after the first routing pass if needed:
- full planetary set
- full dasha timeline
- all conjunctions/aspects
- KP details
- Jaimini details
- bhavat-bhavam
- advanced strength metrics

This keeps routing cheap and focused.

---

## Recommended skill-router input contract

Pi router input should look like this:

```json
{
  "user_question": "What does my Saturn mahadasha mean for marriage?",
  "chart_context": {
    "ascendant_sign": "...",
    "moon_sign": "...",
    "active_dasha_lords": ["Saturn", "Venus"],
    "focus_houses": [7],
    "focus_planets": ["Saturn", "Venus", "Jupiter"],
    "focus_vargas": ["D1", "D9"],
    "matched_yogas": ["..."],
    "matched_doshas": ["..."]
  }
}
```

Router output should be something like:

```json
{
  "skill_tags": [
    "planet/saturn/core",
    "timing/vimshottari/saturn-mahadasha",
    "houses/7th-house/core",
    "relationships/marriage/synthesis",
    "vargas/d9/core"
  ],
  "reasoning": [
    "Question mentions marriage, so 7th-house and D9 are relevant.",
    "Current mahadasha lord is Saturn, so Saturn timing skills are required.",
    "Jupiter and Venus may refine marriage interpretation."
  ]
}
```

---

## My opinion on endpoint design

Do **not** make Pi assemble context by calling all these separately:
- `/chart`
- `/dasha`
- `/vargas`
- `/transits`
- `/yogas`
- `/doshas`

That works, but it is clunky.

Better:
- one aggregator function
- optionally one aggregator endpoint
- one normalized schema version

That gives you a stable boundary between:
- **truth layer** = deterministic engine
- **intelligence layer** = Pi-agentic

---

## Best immediate implementation plan

1. Keep `calculate_chart(...)` untouched.
2. Reuse current helpers already present in `main.py`.
3. Add `build_pi_chart_context(chart, as_of=None)`.
4. Add a lightweight `/pi/chart-context` endpoint only if needed.
5. Feed the router only Tier 1 fields first.
6. Let deeper Pi retrieval request Tier 2 fields on demand.

---

## Final recommendation

If you want the simplest good architecture:

**Pi should consume one normalized chart context object built by the existing backend.**

That gives us:
- zero duplicated astrology math
- clean separation of responsibilities
- easier testing
- easier future repo split
- faster path to working intelligence
