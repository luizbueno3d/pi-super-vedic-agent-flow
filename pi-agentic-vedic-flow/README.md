# Pi-Agentic Vedic Flow

This folder is the incubation space for the **Pi-agentic knowledge and orchestration layer** of Super Vedic Astrology.

## Why this exists

The main Super Vedic app should not become a messy pile of astrology prompts and half-reliable agent memories.

This module exists to keep the architecture clean:
- **deterministic astrology engine** calculates facts
- **Pi-agentic flow** learns, organizes, and retrieves Vedic knowledge
- **LLM runtime** explains chart patterns using chart facts + retrieved knowledge

## Product stance

The right split is:
- **engine** = truth
- **skills** = interpretation heuristics
- **runtime** = synthesis
- **artifacts** = user-facing reading / report / revisions

That means this module should never invent chart data.

## Reserved repository

GitHub repo reserved for later extraction/push:
- `https://github.com/luizbueno3d/pi-agentic-vedic-flow`

For now, this lives inside the main project as an incubator so we can design it close to the working product.

## Initial module layout

- `docs/` — architecture, taxonomy, execution notes
- `prompts/` — future routing / research / synthesis prompts
- `research/` — source curation and ingestion notes
- `skills/` — future generated or hand-written Vedic skills

## First principles

1. Chart facts must come from deterministic calculation.
2. Skills store **rules/checklists/heuristics**, not final readings.
3. Classical Vedic sources outrank random modern blog content.
4. Runtime retrieval should be selective, not dump the whole knowledge base.
5. The knowledge layer should improve over time through research loops and human review.

## Immediate next build targets

1. define the skill taxonomy
2. define the research/curation loop
3. define runtime retrieval and routing
4. define skill file schema
5. define human review rules for skill promotion
