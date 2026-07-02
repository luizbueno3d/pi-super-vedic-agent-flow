# Premium Life Map Refinement Pass

This document protects the quality layer added after the first Life Map pilot retry.

## Why This Exists

The first successful GPT-5.5 pilot proved the architecture works:

1. Universal core Life Map first.
2. Client intake/question second.
3. Deterministic chart facts as the only astrology source.
4. Baseline Grid V2 as the evidence hierarchy.

But the output still had predictable single-pass issues:

- Repetition of the same placements across sections.
- A report-like tone instead of a master-consultation tone.
- Weak hierarchy between primary causes, secondary refinements, and timing triggers.
- Practical guidance that was useful but not concrete enough.

The refinement pass exists to fix those issues without deleting the strengths.

## Implemented Generation Flow

`backend/engine/commercial_ai_reading.py` now runs two model calls for structured AI readings:

1. **Draft pass**
   - Builds the full reading from the immutable `ai_context` and optional `client_intake`.
   - Uses the canonical prompt from `backend/engine/commercial_prompt.py`.

2. **Final refinement pass**
   - Reviews the draft before delivery.
   - Requires valid JSON with the same 12 section codes.
   - Preserves accurate positive themes and stabilizers.
   - Compresses repetition.
   - Sharpens hierarchy.
   - Upgrades textbook paragraphs into consultation-quality synthesis.
   - Keeps the core-first / intake-second architecture.
   - Requires practical guidance with `3-5` concrete actions tied to active timing.

If the refinement pass fails to return valid structured JSON, the draft is preserved and a safe warning is added instead of corrupting the customer artifact.

## Prompt-Level Quality Standard

`backend/engine/commercial_prompt.py` now explicitly asks for:

- A first **reading of a lifetime** standard: memorable, clarifying, useful.
- Preservation of what works: gifts, stabilizers, accurate positive timing, and warmth.
- Aggressive compression of repetition.
- Clear hierarchy: what matters most, what is secondary, and what is only a trigger/refinement.
- Final critique pass before output.
- `3-5` concrete practical actions.

## What Must Not Be Lost

The refinement pass must not make the reading colder or purely critical. It must preserve:

- The client’s real strengths.
- Protective factors.
- Positive timing signatures.
- Clear explanations of technical methods.
- The safe, non-fatalistic tone.
- The universal Life Map structure.
- The client-intake answer after the core frame.

## Astrological Depth Still Missing / Future Roadmap

These are the next candidates for making the Life Map feel more like a true lifetime-level first reading. They should be added only when deterministic extraction and QA are ready.

### 1. Stronger House-Lord Story Arc

Current reading mentions placements well, but the lifetime arc should better synthesize:

- Lagna lord condition.
- 2nd/4th/7th/9th/10th/11th/12th lords by topic.
- House-lord chains: where each life area routes its results.
- D1 house lord + BCC delivery house together.

This would make sections feel less like placement summaries and more like a life architecture.

### 2. Functional Benefic/Malefic Weighting by Ascendant

The planet condition grid should become more interpretive by ascendant:

- Natural benefic/malefic is not enough.
- Functional role for Cancer ascendant matters.
- Yoga-karaka / maraka / dusthana ownership should be weighed carefully.

This improves prioritization: which planet helps, which planet tests, and why.

### 3. Dasha-Lord Deep Dive Across Multiple Layers

Current dasha interpretation is good, but the premium version should deepen:

- Mahadasha lord condition in D1, BCC, D9, D10.
- Antardasha lord condition in D1, BCC, D9/D10 when topic-relevant.
- Relationship between Mahadasha lord and Antardasha lord.
- Dasha lord nakshatra and nakshatra lord chain.
- Pratyantardasha as immediate weather, not the whole story.

This is one of the highest-value upgrades.

### 4. Topic-Specific Vargas Beyond D9/D10

Baseline Grid V2 already stores topic vargas, but the customer reading uses them cautiously. Next premium expansion:

- D2 for resources/value patterns.
- D3 for courage, siblings, initiative, stamina.
- D4 for home/property/rootedness.
- D7 only for children/legacy when relevant.
- D12 for ancestral/parental imprint.
- D30 for hidden difficulties and cautionary patterns.

These must be used as refinement only, never as replacement for D1.

### 5. Nakshatra Narrative Upgrade

Current output names nakshatras, but the lifetime version should do more:

- Ascendant nakshatra as life doorway.
- Moon nakshatra as emotional pattern.
- Sun nakshatra as identity/purpose tone.
- Dasha-lord nakshatra as current chapter flavor.
- Pada nuance only when useful and verified.

This can add richness without overwhelming the client.

### 6. Yogas: From Presence to Scored Meaning

Scored yogas should move from “this yoga exists” to:

- How strong is it?
- What planets carry it?
- Is it supported or obstructed?
- Which life topics does it actually affect?
- Is it active now by dasha?

This prevents random yoga dumping.

### 7. Timing Roadmap Beyond Current Snapshot

The first reading should include enough forward orientation to feel useful:

- Current Mahadasha / Antardasha / Pratyantardasha.
- Next near-term Pratyantardasha when deterministic context includes it.
- Next major Antardasha transition.
- What to emphasize now vs later.

No prediction theater; just timing priorities.

### 8. Arudha and Public Perception Layer

Arudha can help describe:

- How the person is perceived.
- Public/image dynamics.
- Client/audience fit.
- Material manifestation patterns.

This should remain Tier 2 refinement, not core identity.

### 9. Remedial Guidance with Guardrails

Soft remedial guidance can become more concrete while staying safe:

- Behavior-first remedies.
- Rhythm, donation/service, mantra/contemplation only if framed gently.
- No fear-based gemstone or ritual prescriptions.
- No “you must do X or bad things happen.”

### 10. Human Editorial QA Rubric

The final reading should be scored before launch for:

- Repetition.
- Hierarchy.
- Specificity.
- Emotional resonance.
- Factual grounding.
- Practical usefulness.
- Safety.
- Whether it feels like a “first reading of a lifetime.”

## QA Protection

`backend/tests/test_qa.py` now checks:

- The commercial prompt includes final critique/refinement language.
- The prompt asks for the “reading of a lifetime” quality bar.
- The prompt requires `3-5` concrete actions.
- The AI helper makes a draft call plus a final refinement call.
- The helper uses the refined JSON when valid.
- Snapshot/profile/calculation context remains preserved.

## Current Rule

A premium AI Life Map is not considered final after the first generation pass. It must pass through the refinement layer unless the model/provider fails, in which case the preserved draft plus warning is safer than a malformed final artifact.
