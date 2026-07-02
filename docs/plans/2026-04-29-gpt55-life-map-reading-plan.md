# GPT-5.5 Life Map Reading Implementation Plan

> **For Hermes:** Use subagent-driven-development skill to implement this plan task-by-task after Luiz approves the direction.

**Goal:** Upgrade LogiCosmo's paid Life Map Reading from a deterministic placeholder snapshot into a premium GPT-5.5-generated, stored, beginner-safe Vedic astrology report.

**Architecture:** Keep the current single FastAPI/Jinja app. The public LogiCosmo website remains the customer storefront, while the old Vedic Astro dashboard remains the expert/internal cockpit. Paid reading generation must always start from an immutable deterministic chart snapshot, then pass that snapshot to GPT-5.5 for narrative generation, store the result, and render/PDF from stored content only.

**Tech Stack:** FastAPI, Jinja, SQLite for early stage, Stripe Checkout/webhooks, Firebase Auth, existing astrology engine, Codex/ChatGPT OAuth for dev generation, official OpenAI API key for production when needed.

---

## Current confirmed state

- Local repo: `/Users/bueno/vedic-astro`
- Remote: `https://github.com/luizbueno3d/vedic-astro.git`
- Current deployment URL: `https://web-production-db3d.up.railway.app`
- Public landing exists and works at `/`.
- Product page exists and works at `/readings/life-map`.
- Public brand: LogiCosmo.
- Existing expert app remains under the older dashboard routes.
- Current `main` equals `origin/main`.
- Untracked local folder remains: `haptic-vest/`.
- Local stash preserved before pull: `stash@{Wed Apr 29 17:52:25 2026}: On main: hermes-before-pull-ephemeris-local-change`.

## Current reading implementation

Important files:

- `docs/COMMERCIAL_READING_PLAN.md` — product/business plan.
- `LOGICOSMO.md` — public/expert split architecture.
- `backend/engine/commercial_reading.py` — deterministic `life_map_v1` snapshot builder.
- `backend/engine/llm_reading.py` — richer staged AI reading orchestration used by the expert app.
- `backend/engine/ai_provider.py` — provider manager with OpenAI-compatible providers and local ChatGPT OAuth provider support.
- `backend/api/main.py` — routes for public pages, order creation, Stripe checkout/webhook, and generated reading storage.

Current deterministic Life Map sections:

1. Birth Data Confirmation
2. How This Reading Works
3. D1 Foundation
4. Core Identity and Life Pattern
5. KP / Bhava Chalit Lived Shifts
6. Current Mahadasha / Antardasha
7. Important Planetary Placements
8. Jaimini Soul and Work Indicators
9. Strengths and Tensions
10. Practical Guidance
11. Life Map Summary

Existing richer AI blueprint in `llm_reading.py` already wants:

1. Cosmic Blueprint
2. Key BCC Shifts
3. Identity and Psychology
4. Strengths and Natural Gifts
5. Friction, Blind Spots, and Lessons
6. Career, Work, and Material Direction
7. Relationships and Intimacy
8. Health, Energy, and Nervous System
9. Spiritual Pattern and Inner Evolution
10. Current Dasha and Active Timing
11. Practical Advice Now

## Product decision

The sellable customer reading should use the richer 11-section AI blueprint, not the current short deterministic paragraphs.

The deterministic snapshot is still valuable, but its job should change:

- It should provide factual chart data.
- It should provide guardrails and hierarchy.
- It should not be the final customer-facing prose.

GPT-5.5 should produce the final narrative, but only from the supplied structured context. It must not invent placements, karakas, dashas, or unsupported facts.

## Model/provider strategy

### Stage 1 — development / first tiny sales

Use Codex/ChatGPT OAuth-backed generation locally, because expected volume is low.

OpenAI docs confirm Codex supports:

- ChatGPT login for subscription access.
- API key auth for usage-based access.
- `codex login` and `codex login --device-auth` for headless/remote cases.
- Local cached auth at `~/.codex/auth.json`.

The app already has a local provider slot:

- Provider id: `openai_oauth`
- Label: `ChatGPT OAuth (Local)`
- Current base URL: `http://127.0.0.1:10531/v1`
- Current model placeholder: `gpt-5.4`

Implementation should not hardcode this as production infrastructure. Treat it as dev/early manual generation only.

### Stage 2 — production scale

Switch paid generation to official OpenAI API key auth once volume or reliability demands it.

Trigger point suggested by Luiz:

- 1–5 readings/day: OAuth/Codex workflow is probably acceptable for early validation.
- Around 20 readings/day: move to official API key and production-grade queue/retry/cost tracking.

## Reading quality requirements

The reading must feel premium, specific, and grounded. It should not sound like generic AI astrology.

Required behavior:

- Explain terms immediately: Mahadasha, Antardasha, Atma Karaka, Amatya Karaka, Bhava Chalit, D1/Rashi, D9/Navamsha, D10/Dashamsha.
- Prioritize D1/Rashi first.
- Use KP/Bhava Chalit/BCC as lived manifestation, not as replacement for D1.
- Use D9/D10 only as refinement/confirmation.
- Use Jaimini for soul/work/significator lens.
- Use dasha as the main timing backbone.
- Be useful for non-astrologers.
- Include practical advice that follows from chart logic.
- Avoid medical, financial, legal, or deterministic claims.
- Avoid fear, fatalism, doom language, and vague flattery.
- Never invent chart facts.

## Proposed customer-facing reading structure

1. **Your Cosmic Blueprint**
   - What this chart is fundamentally about.
   - Ascendant, Moon, Sun, Atma Karaka, main paradox.

2. **How to Read This Report**
   - Short explanation of the method and hierarchy.
   - D1 first, timing second, refinements after.

3. **Identity and Inner Pattern**
   - Ascendant, Moon, lagna lord, Sun.
   - Psychology and recurring life pattern.

4. **Strengths and Natural Gifts**
   - Strong planets, helpful yogas, supportive houses.
   - Real-life usefulness, not just labels.

5. **Friction, Blind Spots, and Growth Lessons**
   - Weaknesses/doshas/tensions carefully explained.
   - Mechanism + practical correction.

6. **Career, Work, Money, and Material Direction**
   - 10th house, 2nd/6th/11th, D10, Amatya Karaka, dasha relevance.
   - How work actually manifests.

7. **Relationships and Intimacy**
   - 7th house, Venus, Moon, D9, Darakaraka if available.
   - What the person wants, attracts, and must learn.

8. **Health, Energy, and Nervous System**
   - Stress/depletion/recovery patterns only.
   - No diagnosis or medical claims.

9. **Spiritual Pattern and Inner Evolution**
   - 8th/9th/12th, Ketu/Jupiter/Moon, Atma Karaka.
   - Grounded growth path.

10. **Current Timing: Mahadasha / Antardasha / Pratyantardasha**
    - Most important time-sensitive section.
    - Explain active lords through D1 and BCC.
    - Include what to focus on now.

11. **Practical Guidance for the Next Chapter**
    - Concrete behavior, decisions, and reflection prompts.

12. **Life Map Summary**
    - Final integrated synthesis.
    - Short enough to remember.

## Implementation tasks

### Task 1: Separate deterministic snapshot from AI final content

**Objective:** Keep `build_life_map_snapshot()` as factual input, not final prose.

**Files:**

- Modify: `backend/engine/commercial_reading.py`
- Add tests: `backend/tests/test_qa.py`

**Steps:**

1. Preserve current snapshot output for backward compatibility.
2. Add a new structured `ai_context` or `prompt_context` field containing all factual inputs needed by GPT-5.5.
3. Ensure it includes: D1 planets, houses, nakshatras, D9/D10 summaries, KP/BCC shifts, current dasha levels, Jaimini karakas, strengths, yogas, doshas, shadbala/ashtakavarga summaries.
4. Add test asserting `ai_context` exists and includes no empty critical sections.
5. Run `python3 backend/tests/test_qa.py`.

### Task 2: Create commercial AI prompt builder

**Objective:** Build one canonical prompt for paid Life Map generation.

**Files:**

- Create: `backend/engine/commercial_prompt.py`
- Test: `backend/tests/test_qa.py`

**Steps:**

1. Move/duplicate the best guardrails from `llm_reading.py`: reading hierarchy, layer protocol, guided flow, fact guardrails.
2. Add the 12-section customer structure above.
3. Add locale-specific instruction: English or Brazilian Portuguese.
4. Add safety rules for health/money/relationships.
5. Add strict output schema: JSON with stable section codes, title, paragraphs, bullets, summary, model metadata.
6. Test that the prompt contains key guardrails: D1 first, BCC not D7, Rahu/Ketu not chara karakas, no invented facts.

### Task 3: Add AI generation function for paid readings

**Objective:** Generate premium Life Map content with the active provider.

**Files:**

- Create: `backend/engine/commercial_ai_reading.py`
- Modify: `backend/engine/ai_provider.py` if schema/large output support needs adjustment.
- Test: `backend/tests/test_qa.py`

**Steps:**

1. Implement `generate_commercial_life_map(snapshot, locale, owner_email)`.
2. Build system/user prompt from `commercial_prompt.py`.
3. Call active provider through `ai_provider.generate_reading()`.
4. Parse JSON if possible; if model returns Markdown, wrap as fallback.
5. Store model provider/model in snapshot metadata.
6. Add tests with mocked provider response.

### Task 4: Gate AI generation behind payment and config

**Objective:** Paid orders use AI only after confirmed payment; fallback remains deterministic.

**Files:**

- Modify: `backend/api/main.py`
- Modify: `backend/data/database.py` if new fields needed.
- Test: `backend/tests/test_qa.py`

**Steps:**

1. Add an environment/config flag, e.g. `COMMERCIAL_READING_MODE=deterministic|ai`.
2. In `POST /reading-orders/{order_id}/generate`, use AI mode only when paid and provider is configured.
3. If provider is unavailable, return a clear admin/customer-safe error or deterministic fallback depending on launch decision.
4. Store generated content in `generated_readings` exactly once.
5. Ensure repeated generate calls return existing stored reading, not a new model call.

### Task 5: Upgrade stored reading view

**Objective:** Make generated readings look like a real product, not API JSON.

**Current status note (2026-04-30):** The customer stored reading page renders stored section content, keeps raw expert snapshots hidden, links stored-content PDF export, and now includes localized plain-language method notes explaining the snapshot, D1-first hierarchy, KP/Bhava Chalit refinement, D9/D10/Jaimini confirmation, current dasha timing, and non-fatalistic usage.

**Files:**

- Create/modify customer reading template, likely `templates/public/reading_result.html`
- Modify routes in `backend/api/main.py`
- Modify styles: `static/public/styles/site.css`

**Steps:**

1. Add a public/customer route to view one paid generated reading.
2. Render stored section JSON with headings, paragraphs, bullets, summary.
3. Hide expert calculations by default.
4. Add “method notes” in plain language.
5. Keep PDF button disabled/coming-soon until PDF export is implemented.

### Task 6: Add admin/expert review mode

**Objective:** Let Luiz inspect the factual snapshot and final AI reading before trusting it.

**Files:**

- Add route/template under expert/admin namespace.
- Keep existing expert dashboard untouched.

**Steps:**

1. Add expert-only view for generated readings.
2. Show snapshot facts next to AI output.
3. Highlight dasha lords, BCC shifts, Atma/Amatya Karaka.
4. Add “regenerate” only for admin, not customers.

### Task 7: Codex/OAuth dev workflow documentation

**Objective:** Document how early low-volume generation will use Codex/ChatGPT OAuth safely.

**Files:**

- Create: `docs/AI_GENERATION_RUNBOOK.md`

**Steps:**

1. Document `codex login` and `codex login --device-auth` as supported auth paths.
2. Document that `~/.codex/auth.json` is sensitive and must not be committed.
3. Document local provider assumptions: `openai_oauth`, `http://127.0.0.1:10531/v1`.
4. Document production migration path to `OPENAI_API_KEY`.
5. Add volume threshold: use API key around 20/day or when reliability matters.

### Task 8: QA and launch checklist

**Current status note (2026-04-30):** Tasks 1-7 now have local implementations in the current uncommitted worktree, plus stored-content PDF export, admin launch checklist, admin retry coverage, customer method-note QA, and a customer birth-data confirmation checkpoint before paid checkout. The next highest-value task is tightening admin retry safety and customer reading localization before any broader launch.

**Objective:** Prevent broken paid flow.

**Files:**

- Modify: `backend/tests/test_qa.py`
- Create: `docs/LAUNCH_CHECKLIST.md`

**Checks:**

1. `python3 backend/tests/test_qa.py` passes.
2. Public pages work: `/`, `/readings/life-map`, `/login`.
3. Payment gate works: unpaid order cannot generate.
4. Paid order can generate exactly once.
5. Stored reading remains stable after refresh.
6. Reading content language matches order locale.
7. No expert routes are exposed in public nav.
8. No secrets in repo.

## Recommended immediate next Codex task

Ask Codex to tighten admin/customer polish around the now-working paid reading flow.

Suggested Codex prompt:

```text
You are working in /Users/bueno/vedic-astro.
Continue from the existing uncommitted LogiCosmo commercial reading work. Do not touch haptic-vest/ and do not touch git stash.

Implement the next bite-sized task:
1. Add CSRF protection to the admin manual retry form for `/admin/reading-orders/{order_id}/retry-generation`.
2. Localize the stored reading page chrome (`Stored reading`, `Download PDF`, `Product`, `Order`, `Generated`, `Language`) in English and Brazilian Portuguese.
3. Document the `birth_data_confirmed` API requirement in the commercial reading runbook/docs or route message so non-dashboard clients know how to call order creation and checkout.
4. Add/extend backend/tests/test_qa.py coverage for the CSRF gate and stored-reading localization.
5. Run .venv/bin/python backend/tests/test_qa.py and report results.

Do not push, deploy, or wire automatic AI generation from Stripe webhooks.
```
