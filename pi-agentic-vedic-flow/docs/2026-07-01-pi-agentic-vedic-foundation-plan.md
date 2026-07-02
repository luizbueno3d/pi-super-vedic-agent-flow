# Pi-Agentic Vedic Flow Foundation Plan

> **For Hermes:** Use subagent-driven-development skill to implement this plan task-by-task.

**Goal:** Stand up the Pi-agentic Vedic knowledge/orchestration layer as a clean module inside Super Vedic Astrology, with a clear taxonomy, research loop, runtime routing model, and extraction path into its own repository later.

**Architecture:** Keep chart calculation deterministic and isolate Pi-agentic to research, knowledge organization, retrieval, and orchestration. The module should become the Vedic intelligence layer that sits between the chart engine and the final reading generator.

**Tech Stack:** Python orchestration, markdown skill files, deterministic Vedic chart engine, future cron research loops, GitHub repo split path.

---

## What this module is responsible for

- researching Jyotish knowledge from authoritative sources
- storing reusable interpretation skills
- routing runtime questions to the right skills
- merging those skills with chart facts
- supporting future cron-based self-improvement

## What this module is NOT responsible for

- calculating planetary positions
- inventing astrological facts
- storing final user readings as reusable truth
- replacing the chart engine

---

## Phase 1 deliverables

### 1. Skill taxonomy
Define the full category tree for Vedic skills.

### 2. Skill schema
Define the markdown/YAML shape of a skill so future skills stay consistent.

### 3. Research loop
Define how sources are discovered, filtered, summarized, reviewed, and promoted.

### 4. Runtime routing
Define how a question/chart activates only the relevant modules.

### 5. Promotion policy
Define what can become a production skill versus draft knowledge.

---

## Recommended folder ownership

- `docs/skill-taxonomy.md` — canonical skill tree
- `docs/research-loop.md` — crawler/curation/promotion logic
- `docs/runtime-routing.md` — how chart facts trigger skill retrieval
- `docs/skill-schema.md` — file format for skills
- `skills/` — approved production-ready skills
- `research/` — drafts, notes, and source extraction artifacts
- `prompts/` — system prompts for researcher/ranker/router/synthesizer

---

## Build order opinion

1. taxonomy first
2. schema second
3. routing third
4. research loop fourth
5. automatic generation last

Reason: if we let agents create skills before taxonomy and schema exist, we will just manufacture entropy.

---

## Success criteria

- we can point to a clear list of Vedic skill families
- each future skill has a predictable schema
- the runtime can explain why it loaded a given skill
- research artifacts are separable from production skills
- the module can be split into its own repo without chaos
