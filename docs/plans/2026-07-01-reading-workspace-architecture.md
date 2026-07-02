# Super Vedic Astrology — Reading Workspace Architecture

> **For Hermes:** Use subagent-driven-development skill to implement this plan task-by-task.

**Goal:** Transform Super Vedic Astrology from a one-shot reading generator into a persistent, Cursor-like reading workspace where the user iterates on a living astrology document and exports polished outputs at any time.

**Architecture:** Keep the current astrology engine and Codex-backed editorial pipeline as the analysis core. Add a stateful workspace layer around it: chart profile, reading document, revision history, and chat-driven edit operations. The frontend should feel like an AI IDE for readings, not a form app.

**Tech Stack:** Expo Router frontend, FastAPI backend, current Vedic engine, Codex-backed 5-call pipeline, PDF generation, document/session persistence, stateful agent runtime inspired by Pi.

---

## 1. Product model

The central object is not the chat.
The central object is the **Reading Workspace**.

Each workspace contains:
- one person / one chart profile
- one canonical reading document
- many revisions of that document
- one conversation thread attached to the document
- exported artifacts (PDF, maybe HTML later)

### Core principle

**Chat modifies the artifact.**
It should not merely produce disposable answers.

---

## 2. Core entities

### `ChartProfile`
Represents the canonical birth data and calculated chart.

Fields:
- `id`
- `name`
- `birth_date`
- `birth_time`
- `birth_location`
- `latitude`
- `longitude`
- `timezone`
- `chart_json`
- `created_at`
- `updated_at`

### `ReadingWorkspace`
Container for one ongoing reading project.

Fields:
- `id`
- `chart_profile_id`
- `title`
- `status` (`draft`, `generating`, `ready`, `archived`)
- `active_revision_id`
- `created_at`
- `updated_at`

### `ReadingRevision`
A concrete version of the reading document.

Fields:
- `id`
- `workspace_id`
- `parent_revision_id` (nullable)
- `version_label` (v1, v2, etc.)
- `source` (`pipeline`, `chat_edit`, `manual_edit`, `regeneration`)
- `instruction_summary`
- `reading_markdown`
- `section_index_json`
- `created_at`

### `WorkspaceMessage`
Conversation events associated with a workspace.

Fields:
- `id`
- `workspace_id`
- `revision_id` (nullable but usually present)
- `role` (`user`, `assistant`, `system`)
- `content`
- `operation_type` (`question`, `edit_request`, `clarification`, `status`)
- `created_at`

### `ExportArtifact`
Generated outputs tied to a revision.

Fields:
- `id`
- `workspace_id`
- `revision_id`
- `kind` (`pdf`, `html`, `txt`)
- `file_path`
- `created_at`

---

## 3. UX model

## Left sidebar
Shows:
- workspaces / saved charts
- revision history
- sections list

## Center panel
Shows the reading document itself:
- structured sections
- rich reading cards
- editable / regenerable blocks later

## Right panel or bottom panel
Shows the chat / instruction thread:
- "expand second house"
- "rewrite career section with more specificity"
- "add nakshatra analysis"
- "remove repetitive advice"

## Top actions
- Generate reading
- Export PDF
- Save version
- Restore previous version
- Deepen section

---

## 4. How chat should work

Not every message should be treated the same.

### Message classes

1. **Q&A request**
   - answer a question grounded in the chart and active reading
   - does not necessarily modify the reading

2. **Edit request**
   - modifies the active reading revision
   - creates a new revision
   - example: "expand relationship section"

3. **Regeneration request**
   - re-run part of the pipeline or rewrite a section from scratch
   - example: "rewrite the career analysis more deeply"

4. **Structural instruction**
   - changes how the reading is organized
   - example: "move remedies to the end"

### Golden rule

If the user asks for a lasting improvement, create a **new revision**.
If the user only asks a transient question, return an answer without mutating the document.

---

## 5. Backend service architecture

### Existing services to keep
- chart calculation engine
- knowledge base / fact verification
- Codex-backed LLM client
- 5-call editorial pipeline
- PDF generation

### New services to add

#### `workspace_service.py`
Responsibilities:
- create/load workspace
- create revisions
- set active revision
- list revision history

#### `document_ops_service.py`
Responsibilities:
- apply user edit instructions to reading content
- update a single section or whole document
- generate revision metadata

#### `workspace_chat_service.py`
Responsibilities:
- classify user instruction
- route to Q&A vs edit vs regeneration
- attach chart + active revision context

#### `export_service.py`
Responsibilities:
- generate PDF for any revision
- manage artifact registry

---

## 6. API design

### `POST /api/workspaces`
Create a workspace from birth data.

### `GET /api/workspaces/:id`
Get workspace metadata + active revision.

### `POST /api/workspaces/:id/generate`
Generate initial reading from chart data.

### `POST /api/workspaces/:id/chat`
Send a workspace message.
Request body should include:
- `message`
- `mode` (`auto`, `question`, `edit`, `regenerate`)

Response should include:
- assistant reply
- whether a new revision was created
- new active revision if applicable

### `GET /api/workspaces/:id/revisions`
List revisions.

### `POST /api/workspaces/:id/revisions/:revision_id/activate`
Restore a revision as active.

### `POST /api/workspaces/:id/export/pdf`
Export the current or chosen revision as PDF.

---

## 7. Agent/runtime direction

Do **not** model this as a plain chat bot.
Model it as a **stateful agent editing environment**.

This is why Pi is a better backend inspiration than OpenCode.

### Why Pi-style runtime fits
- stateful agent core
- event streaming
- embedding-friendly
- customizable prompts and context transforms
- easier to treat the reading as app state

### Why OpenCode is still useful
- strong UX inspiration
- session/workspace feel
- side panels / artifact-centric interaction model
- helpful benchmark for responsiveness and affordances

---

## 8. Prompting model for workspace edits

The edit agent should receive:
- chart summary
- active reading revision
- user instruction
- optional target section
- constraints: preserve truth, avoid generic fluff, keep style coherent

### Example edit prompt shape

System:
- You are editing a Vedic astrology reading document.
- Preserve factual grounding in the chart.
- Rewrite only the requested portion unless asked to restructure more broadly.
- Return clean reading text, not reasoning.

User payload:
- chart summary
- active revision
- instruction: "Expand second house and make it more practical"

### Output mode
- either full revised document
- or section patch + merge strategy

For MVP, returning the full revised document is simpler.

---

## 9. Revision strategy

Every meaningful edit creates a new revision.

### Why
Because this is closer to editing than chatting.
Users need:
- undo
- compare
- restore
- confidence that improvements are not destructive

### Revision metadata should capture
- what changed
- why it changed
- who initiated it (user request or generation pipeline)

---

## 10. MVP implementation order

### Phase A — shell
- replace current placeholder form UI with workspace layout
- static left sidebar / center reading panel / right chat panel
- fake local state first

### Phase B — initial workflow
- create workspace from birth data
- run initial reading
- show active reading document
- export PDF

### Phase C — iterative editing
- chat endpoint that creates new revisions
- revision history in sidebar
- activate old revisions

### Phase D — polish
- diff view
- targeted section edits
- richer export formats
- deeper retrieval from learned knowledge assets

---

## 11. Design opinion

The UI should feel like:
- Cursor for meaning
- Notion for readability
- premium astrology brand for emotional tone

Not:
- a loud zodiac app
- a basic chatbot
- a dashboard full of noisy widgets

### Visual direction
- dark indigo background
- gold / lilac accents
- strong typography
- soft card boundaries
- clean spacing
- minimal celestial symbolism

---

## 12. Hard rule for product quality

**Nothing valuable should stay trapped in chat.**

If the user improves, corrects, expands, or sharpens the reading,
that improvement must be capturable in the document and exportable.

That is the core product advantage.

---

## 13. Recommended next coding step

Build the **frontend workspace shell first** using mocked state:
- sidebar
- document panel
- chat panel
- action bar
- sample revision list

Then wire the real backend.

That is the fastest path to seeing whether the product feels right.
