# Cosmic Compass Advanced Module Implementation Plan

> **For Hermes:** Use subagent-driven-development skill to implement this plan task-by-task.

**Goal:** Add Cosmic Compass as an advanced LogiCosmo product/module: a Vedic relocation and travel-fit guide that takes a birth profile, destination, and intention, then returns deterministic sidereal chart highlights plus a destination fit score and map-ready result.

**Architecture:** Keep Life Map as the core product. Add Cosmic Compass as a separate advanced product/add-on that reuses the existing birth profile, ephemeris, KP/Bhava Chalit, dasha, Baseline Grid V2, and AI reading infrastructure. The deterministic engine must create the relocation/travel evidence first; AI may only explain and synthesize that evidence after it is computed and scored.

**Tech Stack:** FastAPI, Jinja templates, SQLite, existing `backend/engine/*` astrology modules, geocoding utilities, structured JSON snapshots, optional Leaflet/OpenStreetMap for the interactive map.

---

## Product Definition

**Working name:** Cosmic Compass

**Positioning:** Advanced module / add-on to the paid Life Map product ladder.

**User flow:**

`login -> birth profile -> Cosmic Compass -> enter destination + intention -> deterministic relocation snapshot -> map + fit score + AI explanation -> optional stored report/PDF`

**Intentions for MVP:**

- `career`
- `love_relationships`
- `spiritual_growth`
- `home_belonging`
- `study_teaching`
- `healing_retreat`

**Core rule:** Cosmic Compass is not generic travel content. It must be deterministic Jyotish first, narrative second.

---

## Astrological Model

### 1. Natal foundation

Use existing birth-profile calculation as the invariant base:

- D1/Rashi planetary longitudes
- Moon, Sun, Ascendant
- Nakshatras
- Current Vimshottari dasha
- Critical condition flags: combustion, retrograde, debility, exaltation, close conjunction, etc.
- Baseline Grid V2 hierarchy

### 2. Destination relocation layer

For a destination, keep the birth moment fixed but change the geographic coordinates:

- Same UTC birth instant
- Same planetary longitudes
- New destination latitude/longitude
- Recomputed local Ascendant and houses for destination
- Recomputed KP/Bhava Chalit style delivery if available

This creates a **relocated chart**: not a new birth chart, but a local expression map of the original birth moment.

### 3. Intention weighting

Each intention maps to weighted houses and supporting indicators:

- **career:** 10th, 6th, 11th, 2nd; Sun, Saturn, Mars, Mercury; D10 if used cautiously
- **love_relationships:** 7th, 5th, 2nd, 4th; Venus, Moon, Jupiter; relationship afflictions as cautions
- **spiritual_growth:** 9th, 12th, 8th, 5th; Jupiter, Ketu, Saturn, Moon; dasha support
- **home_belonging:** 4th, Moon, Venus, 2nd, 12th; stability vs isolation cautions
- **study_teaching:** 5th, 9th, Mercury, Jupiter, Sun; dasha and nakshatra support
- **healing_retreat:** 6th, 8th, 12th, Moon, Ketu, Saturn; not framed fatalistically

### 4. Scoring model

Create a transparent score, not a mystical black box:

- `fit_score`: 0-100
- `support_score`: how much the destination supports the selected intention
- `friction_score`: how much pressure or instability the destination activates
- `timing_score`: whether current dasha supports using that place now
- `confidence`: low/medium/high based on input accuracy and calculation completeness

Output must include evidence, not just a number.

---

## Task 1: Add Cosmic Compass product code constants

**Objective:** Register Cosmic Compass as a separate product/module without touching Life Map generation.

**Files:**
- Modify: `backend/engine/commercial_reading.py`
- Modify: `backend/data/database.py`
- Test: `backend/tests/test_qa.py`

**Steps:**
1. Add product code `cosmic_compass` in the commercial/product seed layer.
2. Add localized title/description keys.
3. Add QA confirming `life_map` remains unchanged and `cosmic_compass` is available as a separate product.

---

## Task 2: Create deterministic relocation engine

**Objective:** Compute destination-specific relocation data from an existing birth profile.

**Files:**
- Create: `backend/engine/cosmic_compass.py`
- Test: `backend/tests/test_qa.py`

**Function shape:**

```python
def build_cosmic_compass_snapshot(
    chart,
    profile: dict,
    destination: dict,
    intention: str,
    as_of=None,
    locale='en',
) -> dict:
    ...
```

**Snapshot must include:**

- `product_code: cosmic_compass`
- `template_version: cosmic_compass_v1`
- immutable profile snapshot
- destination name/lat/lon/country
- intention
- natal highlights
- relocated ascendant/house highlights
- current timing
- critical condition flags
- score breakdown
- map payload

---

## Task 3: Add intention scoring rules

**Objective:** Convert Jyotish evidence into transparent destination-fit scoring.

**Files:**
- Modify: `backend/engine/cosmic_compass.py`
- Test: `backend/tests/test_qa.py`

**Scoring principles:**

- Do not claim a city is “good” universally.
- Score only relative to the stated intention.
- Surface both support and friction.
- Combustion/conjunction/retrograde/debility must affect interpretation priority, not be buried.
- Current dasha should change timing guidance: “good place, wrong timing” is possible.

---

## Task 4: Add API routes

**Objective:** Expose a protected Cosmic Compass endpoint for the app.

**Files:**
- Modify: `backend/api/main.py`
- Test: `backend/tests/test_qa.py`

**Routes:**

- `GET /cosmic-compass` — form page
- `POST /cosmic-compass/snapshot` — returns deterministic snapshot
- Later: `POST /cosmic-compass/{order_id}/generate` if monetized like Life Map

---

## Task 5: Add UI page with destination form and map payload

**Objective:** Create the first usable Cosmic Compass page.

**Files:**
- Create: `templates/public/cosmic_compass.html`
- Modify: `templates/dashboard.html`
- Modify: `locales/en.json`
- Modify: `locales/pt-BR.json`
- Test: `backend/tests/test_qa.py`

**UI fields:**

- Birth profile selector
- Destination search/name
- Destination latitude/longitude hidden fields or manual fallback
- Intention dropdown
- Optional notes: “What are you considering this place for?”

**Results:**

- Fit score
- Best-supported themes
- Caution themes
- Current timing note
- Map marker/payload
- Explanation of how relocation chart works

---

## Task 6: Add AI explanation layer

**Objective:** Let AI explain the deterministic score without inventing astrology.

**Files:**
- Create: `backend/engine/cosmic_compass_prompt.py`
- Modify: `backend/engine/commercial_ai_reading.py` or create separate helper
- Test: `backend/tests/test_qa.py`

**Prompt rules:**

- Use deterministic `cosmic_compass_context` only.
- Explain relocation as “local expression of the natal chart,” not a new destiny.
- Interpret both support and friction.
- Mention critical condition flags when relevant.
- No fear-based travel warnings.
- No promises: avoid “you will find love/career success there.”

---

## Task 7: Add stored report/export support

**Objective:** Make Cosmic Compass persistable and monetizable later.

**Files:**
- Modify: `backend/data/database.py`
- Modify: `backend/api/main.py`
- Modify: existing generated reading/export storage if product-generic enough
- Test: `backend/tests/test_qa.py`

**Rule:** Stored snapshots must include destination and intention so future engine changes do not silently alter purchased Cosmic Compass reports.

---

## MVP Acceptance Criteria

- User can select a birth profile.
- User can enter a destination and intention.
- System returns deterministic natal highlights and relocated destination highlights.
- System returns a transparent 0-100 fit score with support/friction/timing components.
- Critical flags like combustion and close conjunction affect interpretation priority.
- AI, if enabled, explains only the deterministic evidence.
- QA passes with Life Map unchanged.

---

## Strategic Note

Cosmic Compass should not replace Life Map. It should be the first advanced module after Life Map because it is concrete, visual, and easy to understand: “where should I go for this chapter of life?”

The correct product ladder becomes:

1. Life Map Reading — who you are and what chapter you are in.
2. Cosmic Compass — where different places activate/support/friction that chart.
3. Compatibility / Relationship Map.
4. Career/Vocation Map.
5. Annual Timing / Dasha Year Map.
