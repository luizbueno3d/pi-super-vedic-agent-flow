# Life Map Intake + Multi-Pass Generation Implementation Plan

> **For Hermes:** Use subagent-driven-development skill to implement this plan task-by-task.

**Goal:** Upgrade LogiCosmo's Life Map product from a single chart-generated report into a premium, client-aware reading that combines deterministic Vedic astrology facts, pre-purchase client intake, current/next timing, and multi-pass AI synthesis.

**Architecture:** Keep the astrology engine deterministic and auditable. Add a customer intake layer before checkout, store it immutably with the paid order/generation snapshot, then generate the final reading through a staged pipeline: fact curation → universal core-frame construction → current/next timing interpretation → client-focus mapping → final narrative → quality/jargon review. The final customer artifact must first deliver the same structured core Life Map every client receives, then answer the client's stated questions using chart facts plus explicitly supplied client context.

**Tech Stack:** FastAPI, Jinja templates, SQLite, existing commercial reading engine, existing AI provider abstraction, Stripe checkout flow, `backend/tests/test_qa.py`.

---

## Product Direction

The Life Map Reading should not feel like generic astrology output. It should feel like a premium consultation. Its structure must be consistent across clients, but the content inside that structure must be specific to the person's chart.

The reading has two layers:

1. **Layer 1 — Universal core Life Map frame**
   - Comes first for every client.
   - Uses the same section structure across all customers.
   - Explains the person's D1 foundation, refinement layers, current period, next period, and integrated life pattern before answering intake questions.
   - Changes by chart facts: one client may have Moon in Scorpio, another Moon in Libra; one may have Leo rising, another Cancer rising, etc. The architecture stays the same while the facts and synthesis change.

2. **Layer 2 — Client focus response**
   - Comes after the core frame exists.
   - Uses the guided intake answers to apply the chart to the client's stated questions, decisions, and pressure points.
   - Must not replace, shrink, or reorder the core reading.
   - Must clearly separate chart-derived statements from client-supplied context.

Inputs must include:

1. **Core birth chart energy**
   - D1/Rashi as the foundation.
   - Lagna, lagna lord, Moon, Sun, house lords, dignity, conjunctions, aspects.

2. **Refinement layers**
   - D9/Navamsha for relationship, maturity, and dharma refinement.
   - D10/Dashamsha for career/public role refinement.
   - Bhava Chalit / BCC for lived manifestation and house-shift delivery.
   - Jaimini karakas for soul/work roles.

3. **Timing**
   - Current Mahadasha.
   - Current Antardasha.
   - Current Pratyantardasha when present.
   - The next near-term period after the current one so guidance feels forward-looking.

4. **Client intake**
   - What the client is facing now.
   - What they want clarity on.
   - Career/money pressure points.
   - Relationship/family pressure points.
   - Health/energy/stress patterns, handled safely and non-medically.
   - Spiritual or life-direction questions.
   - Optional free-form context.

5. **Plain-language quality**
   - No unexplained jargon.
   - Every technical term gets an immediate translation and client-life implication.
   - The reading must distinguish chart-derived statements from client-supplied context.

## Baseline Grid V2 — Jyotish Layers To Audit And Integrate

The current baseline already includes the right spine: D1, D9, D10, Bhava Chalit/BCC, Jaimini karakas, Vimshottari dasha, yogas/doshas, Shadbala, and Ashtakavarga. Baseline Grid V2 is now implemented as a weighted astrology grid: the richest/highest-signal factors come first, weaker or more speculative factors stay secondary or become internal evidence only. See `docs/BASELINE_GRID_V2.md` for the implementation details.

**Implemented storage:**
- `calculation_snapshot.baseline_grid_v2`
- `ai_context.baseline_grid_v2`

**Implemented engine:**
- `backend/engine/baseline_grid.py`

**Implemented QA:**
- `backend/tests/test_qa.py` asserts the grid exists, contains Tier 1/Tier 2/Tier 3 layers, and reaches the AI context/prompt.

**Tier 1 — Must-have for the premium core frame**
- **Lagna triad:** Lagna, lagna lord, Moon, and Sun as the identity backbone, with house lordship and dignity.
- **Planet condition grid:** sign dignity, house placement, combustion, retrograde status, planetary war if available, and functional benefic/malefic role by ascendant.
- **Nakshatra layer:** Ascendant nakshatra, Moon nakshatra, Sun nakshatra, dasha-lord nakshatras, pada, and nakshatra lord links. This is probably the biggest missing interpretive richness.
- **Dasha planet condition:** current Mahadasha/Antardasha/Pratyantardasha lords interpreted by D1 house, lordship, dignity, nakshatra, BCC house, D9/D10 status, and relationship to Lagna/Moon.
- **House strength and themes:** angular/trinal/dusthana/upachaya emphasis, house lord strength, and where the chart concentrates life force.
- **Aspect quality:** classical graha drishti, conjunction closeness, and whether the dasha lords activate each other.

**Tier 2 — Strong refinement once Tier 1 is stable**
- **Arudha Lagna and key Arudhas:** especially AL, A10, A7, and A2 for image, work visibility, relationships, and resources.
- **Jaimini expansion:** not only Atmakaraka/Amatyakaraka, but Darakaraka, Putrakaraka, Gnatikaraka, Matrikaraka, Pitrikaraka, Karakamsha, and Jaimini rashi drishti where implemented safely.
- **Additional vargas by topic:** D2 for resources, D3 for courage/siblings/initiative, D4 for home/property, D7 for children/creative lineage, D12 for parents/ancestry, D30 for difficult patterns. Use only when topic-relevant and verified.
- **Yogas with scoring:** stop listing yogas flatly; score by involved planet strength, house relevance, dignity, and dasha activation.
- **Transits/gochar:** use mainly Saturn, Jupiter, Rahu/Ketu and only as present/near-term activation layered over dasha, not as the main promise.

**Tier 3 — Useful but should stay cautious/internal at first**
- **Avasthas:** planetary states for maturity/condition if formulas are verified.
- **Tithi, vara, yoga, karana, paksha:** birth temperament and spiritual tone, useful for flavor but not central life prediction.
- **Upagrahas and special lagnas:** only after calculation confidence is high.
- **Remedial suggestions:** only soft behavioral/spiritual suggestions; avoid fear-based remedies or expensive prescriptions.

**Product rule:** Tier 1 should become part of the universal core Life Map. Tier 2 should enter as topic-specific refinement. Tier 3 should remain internal or optional until verified by QA and by sample readings.

---

## Task 1: Add Client Intake Data Model

**Objective:** Store pre-purchase client focus answers without mixing them into raw profile birth data.

**Files:**
- Modify: `backend/data/database.py`
- Modify: `backend/tests/test_qa.py`

**Steps:**
1. Add a table such as `reading_order_intake` or add a JSON column to `reading_orders` if that is simpler for the current SQLite schema.
2. Store intake by `order_id`, `owner_email`, `locale`, `answers_json`, `created_at`, `updated_at`.
3. Add migration logic for existing databases.
4. Add helper functions:
   - `store_reading_order_intake(order_id, owner_email, intake)`
   - `get_reading_order_intake(order_id, owner_email)`
5. Add QA asserting owner-scoped storage and retrieval.

**Verification:**
Run:
```bash
.venv/bin/python backend/tests/test_qa.py
```
Expected: all tests pass.

---

## Task 2: Add Pre-Purchase Intake UI

**Objective:** Ask focused questions before checkout so the premium reading can answer the actual client, not an anonymous chart.

**Files:**
- Modify: `templates/dashboard.html`
- Modify: `static/public/styles/site.css`
- Modify: `locales/en.json`
- Modify: `locales/pt-BR.json`
- Modify: `backend/api/main.py`
- Test: `backend/tests/test_qa.py`

**Suggested intake prompts:**
- What is the main life question or decision you want this reading to help with?
- What are you currently facing in career, work, or money?
- What are you currently facing in relationships, family, or intimacy?
- What patterns in your health, energy, stress, or emotional life do you want to understand? Avoid medical details; this is for energetic/life-pattern guidance only.
- What spiritual, creative, or life-purpose question keeps returning for you?
- Is there anything else the astrologer should know before writing your reading?

**Steps:**
1. Add the intake form in the Life Map purchase card before checkout.
2. Keep birth-data confirmation separate from intake.
3. Save intake before creating checkout, or include intake in the checkout/order creation request.
4. Do not require long answers; allow short answers but require at least one meaningful focus field before paid AI mode.
5. Add tests that the dashboard includes intake fields and that checkout/order flow can persist intake.

---

## Task 3: Include Intake In Immutable Generation Snapshot

**Objective:** Make retries and stored readings stable even if the customer edits their answers later.

**Files:**
- Modify: `backend/api/main.py`
- Modify: `backend/engine/commercial_reading.py`
- Modify: `backend/tests/test_qa.py`

**Steps:**
1. When generating a paid reading, load the saved order intake.
2. Add it to the generation snapshot as `client_intake`.
3. Ensure failed-generation retry uses the stored failed snapshot, including original intake.
4. Add a regression test: save intake, fail generation, edit intake/source data, retry, assert generator receives the original stored intake.

---

## Task 4: Add Next Timing Period To AI Context

**Objective:** Include current and near-next dasha timing so the reading can answer “what now, and what is coming next?”

**Files:**
- Modify: `backend/engine/commercial_reading.py`
- Test: `backend/tests/test_qa.py`

**Steps:**
1. Extend `current_dasha` context to include the next Antardasha/Pratyantardasha where calculable.
2. Keep exact dates and lord names.
3. Add plain labels for non-astrologers:
   - Mahadasha = long life chapter.
   - Antardasha = sub-chapter inside the long chapter.
   - Pratyantardasha = short current activation window.
4. Add QA asserting current and next timing fields are present for the known Luiz profile fixture.

---

## Task 5: Convert Single-Shot Generation To Multi-Pass Pipeline

**Objective:** Stop asking one model call to do everything. Generate a higher-quality paid product through staged prompts that preserve a consistent core reading before answering intake.

**Files:**
- Modify: `backend/engine/commercial_ai_reading.py`
- Modify: `backend/engine/commercial_prompt.py`
- Test: `backend/tests/test_qa.py`

**Pipeline:**
1. **Pass A — Fact Curator**
   - Input: `ai_context` only.
   - Output: concise factual evidence map, no client narrative.
   - Purpose: prevent hallucination.

2. **Pass B — Universal Core Frame Builder**
   - Input: evidence map only.
   - Output: the fixed Life Map structure every client receives: D1 foundation, D9/D10/Bhava Chalit/BCC/Jaimini refinement, present timing, next timing, and integrated synthesis.
   - Purpose: make sure every client gets the full base reading before the reading becomes question-focused.

3. **Pass C — Timing Interpreter**
   - Input: evidence map + core frame + current/next dasha.
   - Output: current and next-period interpretive priorities.
   - Purpose: make the core reading timely.

4. **Pass D — Client Focus Mapper**
   - Input: evidence map + core frame + timing + `client_intake`.
   - Output: which intake questions should be answered after the core frame, especially in `practical_guidance` and `life_map_summary`.
   - Purpose: personalize without letting intake replace the base reading.

5. **Pass E — Final Narrative Writer**
   - Input: evidence map + core frame + timing map + client focus map + required section schema.
   - Output: final JSON with the 12 section codes.
   - Purpose: premium customer artifact.

6. **Pass F — Quality/Jargon Review**
   - Input: final JSON + glossary rules.
   - Output: corrected final JSON.
   - Checks:
     - Layer 1/core frame appears before Layer 2/intake answers;
     - no unexplained jargon;
     - no invented facts;
     - no fatalistic claims;
     - answers client intake after the core reading is established;
     - sections are complete;
     - language matches locale.

**Implementation note:** Preserve deterministic mode as default. Multi-pass applies only in AI mode.

---

## Task 6: Add Prompt/Output Quality Gates

**Objective:** Fail or retry low-quality AI output before storing it as the paid customer artifact.

**Files:**
- Modify: `backend/engine/commercial_ai_reading.py`
- Test: `backend/tests/test_qa.py`

**Checks:**
- Exactly 12 required section codes.
- Each section has at least 2 meaningful paragraphs.
- No raw unexplained jargon: D1, D9, D10, BCC, Bhava Chalit, Mahadasha, Antardasha, Pratyantardasha, Atmakaraka, Amatyakaraka, Jaimini must be explained near first use.
- If `client_intake` exists, `practical_guidance` explicitly answers it after the core reading frame is already established.
- No secret-shaped strings.
- No medical, financial, legal, or fatalistic predictions.

---

## Task 7: Add Admin Preview And Approval For Early Launch

**Objective:** Let Luiz inspect early generated readings before trusting full automation.

**Files:**
- Modify: `templates/admin/commercial_reading_review.html`
- Modify: `backend/api/main.py`
- Test: `backend/tests/test_qa.py`

**Steps:**
1. Show intake answers beside factual chart context and final reading.
2. Show provider/model/prompt version/pass count.
3. Add quality warnings if jargon or missing sections are detected.
4. Keep retry/regenerate admin-only and CSRF-protected.
5. Do not expose admin review on public/customer pages.

---

## Launch Standard

We should not call the product launch-ready until:

- The customer can submit intake before checkout.
- The final reading preserves the two-layer architecture: universal core Life Map first, client intake response second.
- The final reading uses chart facts + intake together without letting intake replace the base structure.
- The AI path runs through multi-pass generation or equivalent staged quality control.
- The output explains jargon naturally.
- The reading stores permanently and is idempotent.
- Failed generations are retryable without changing birth data or intake facts.
- QA covers payment gate, storage, retries, intake, and jargon quality.
- Luiz’s own reading feels “damn, that’s me” without relying on private knowledge the system should not have.
