# Baseline Grid V2 — LogiCosmo Life Map

Baseline Grid V2 is the weighted Jyotish evidence layer for the premium Life Map reading. It exists to stop the reading from being a flat list of chart facts and instead give the AI a structured hierarchy of what matters most.

## Product Rule

- **Tier 1 is core evidence.** It belongs in the universal Life Map frame for every paid reading.
- **Tier 2 is topic-specific refinement.** Use it when relevant to career, money, relationship, family, timing, or client intake.
- **Tier 3 is cautious/internal.** It may color interpretation, but it must not create strong claims until formulas are verified and sample readings prove value.

## Implemented Files

- `backend/engine/baseline_grid.py`
- `backend/engine/commercial_reading.py`
- `backend/engine/commercial_prompt.py`
- `backend/tests/test_qa.py`
- `docs/plans/2026-05-01-life-map-intake-multipass-generation.md`
- `docs/COMMERCIAL_READING_PLAN.md`

## Where It Appears

`build_life_map_snapshot(...)` now stores:

- `calculation_snapshot.baseline_grid_v2`
- `ai_context.baseline_grid_v2`

The commercial prompt now tells the model to use Baseline Grid V2 before writing the premium Life Map.

## Tier 1 — Core Evidence

These are now generated for every Life Map snapshot:

- **Lagna triad**
  - Lagna / Ascendant
  - Lagna lord
  - Moon
  - Sun
  - Rule: identity starts from Lagna and Lagna lord, then Moon, then Sun.

- **Planet condition grid**
  - Sign
  - D1 house
  - BCC/KP house
  - Ruled houses
  - Kendra/trikona/dusthana/upachaya tags
  - Dignity
  - Sign-lord relationship
  - Combustion status
  - Retrograde status
  - Functional benefic/malefic leaning by ascendant
  - Nakshatra and pada
  - D9 sign
  - D10 sign

- **Nakshatra layer**
  - Ascendant nakshatra
  - Moon nakshatra
  - Sun nakshatra
  - Current dasha-lord nakshatras
  - Pada and degree context

- **Dasha-lord condition**
  - Current Mahadasha, Antardasha, and Pratyantardasha lords
  - Each lord’s D1 house, BCC house, dignity, nakshatra, D9/D10 signs, lordship, and relationship to Lagna and Moon

- **House strengths**
  - House lord
  - Lord house
  - Lord dignity
  - Lord Shadbala score
  - Ashtakavarga score
  - Angular/trinal/dusthana/upachaya emphasis

- **Aspect quality**
  - Classical graha drishti
  - Conjunctions
  - Tight conjunctions
  - Close aspects

## Tier 2 — Refinement

These are now generated but should be used only when relevant:

- **Arudha**
  - AL
  - A2
  - A7
  - A10
  - Rule: use for image/perceived manifestation, not inner essence.

- **Expanded Jaimini**
  - All 7 Chara Karakas
  - Karakamsa
  - Jaimini rashi drishti
  - Rule: role-based refinement; do not override D1/dasha.

- **Topic vargas**
  - D2 resources
  - D3 courage/initiative/siblings
  - D4 home/property
  - D7 children/creative lineage
  - D12 parents/ancestry
  - D30 difficult patterns
  - Rule: topic-specific only; do not override D1.

- **Scored yogas**
  - Yogas now carry evidence scores from planet dignity, house support, and dasha activation.
  - Rule: score evidence strength, never promise fixed outcomes.

- **Transit triggers**
  - Saturn
  - Jupiter
  - Rahu
  - Ketu
  - Rule: present/near-term activation over the dasha baseline, not standalone prediction.

## Tier 3 — Cautious/Internal

These are present but guarded:

- **Avasthas**
  - Simple degree-state heuristic: bala, kumara, yuva, vriddha, mrita.
  - Use cautiously.

- **Panchanga birth tone**
  - Vara
  - Tithi index
  - Paksha
  - Yoga index
  - Karana index
  - Use as temperament flavor only.

- **Upagraha status**
  - Explicitly marked unimplemented.
  - Do not use Upagrahas or special lagnas in customer readings until verified by QA.

- **Soft remedial guidance**
  - Behavioral/spiritual alignment only.
  - No fear-based remedies, expensive prescriptions, medical claims, or guaranteed outcomes.

## Prompt Rule

The final customer reading should not dump these techniques. It should translate the evidence into plain English:

- “Venus Mahadasha” should become “the long life chapter is being activated through Venus themes, but Venus must be judged by its house, lordship, dignity, BCC house, D9/D10 support, and nakshatra.”
- “Moon in Anuradha” should become a lived emotional pattern, not an unexplained Sanskrit label.
- “A10” should become public/work image, only if it actually adds signal.

## QA Protection

`backend/tests/test_qa.py` now checks that:

- `baseline_grid_v2` exists in the calculation snapshot.
- Tier 1 includes the six must-have layers.
- Lagna lord is identified.
- Moon nakshatra depth is preserved.
- Current Mahadasha lord condition is present.
- Dasha-lord BCC house is included.
- Tier 2 includes Arudha, expanded Jaimini, topic vargas, scored yogas, and transit triggers.
- Tier 3 includes avasthas, panchanga birth tone, Upagraha guard status, and soft remedial guidance.
- The AI context includes Baseline Grid V2.
- The commercial prompt requires the Baseline Grid V2 audit.

## Verification Command

```bash
.venv/bin/python -m py_compile backend/engine/baseline_grid.py backend/engine/commercial_reading.py backend/engine/commercial_prompt.py
.venv/bin/python backend/tests/test_qa.py
```
