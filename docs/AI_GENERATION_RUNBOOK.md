# AI Generation Runbook

This runbook covers the early, low-volume workflow for generating paid LogiCosmo Life Map readings with AI assistance. It is intentionally conservative: Codex/ChatGPT OAuth can help during development and first manual validation sales, but it is not production payment-triggered backend infrastructure.

## Scope

- Use this workflow for development, internal QA, and early manual/admin-assisted generation only.
- Do not wire local Codex/ChatGPT OAuth directly to automatic Stripe webhook generation.
- Do not depend on a developer laptop, a local OAuth session, or a local proxy for production customer delivery.
- Keep deterministic generation available as the fallback mode while AI generation is being validated.

The recommended threshold is:

- `1-5` readings/day: local OAuth-assisted manual generation may be acceptable for validation.
- Around `20` readings/day, or earlier if reliability matters: migrate to official server-side OpenAI API key infrastructure with durable jobs, retries, monitoring, and cost tracking.

## Local OAuth Setup

Codex supports ChatGPT OAuth login for local development. Use one of these paths on the development machine:

```bash
codex login
```

For headless or remote environments where browser login is not practical:

```bash
codex login --device-auth
```

After login, Codex stores local auth material under:

```text
~/.codex/auth.json
```

Treat this file as sensitive credential material:

- Never commit it.
- Never copy it into the repository.
- Never print it in logs, screenshots, docs, issue comments, or support messages.
- Never deploy it to Railway or any production host.
- Do not use it as a substitute for production API-key management.

## Local Provider Assumptions

The app's early local provider assumption is an OpenAI-compatible local endpoint exposed by Codex/ChatGPT OAuth tooling:

- Provider id: `openai_oauth`
- Base URL: `http://127.0.0.1:10531/v1`
- Secret handling: no repository-stored secrets; auth stays in the local Codex auth cache.

These values are local development assumptions only. They should not be treated as a public service, a durable dependency, or a server-side production provider.

## Reading Mode

Generation mode is controlled by:

```text
COMMERCIAL_READING_MODE=deterministic|ai
```

Use `deterministic` when:

- The local OAuth provider is unavailable.
- A paid customer delivery needs a guaranteed fallback.
- QA is verifying chart facts or stored-reading behavior without model variability.
- Production has not yet been migrated to official server-side OpenAI API access.

Use `ai` only when all provider prerequisites are satisfied:

- The reading has a confirmed paid entitlement.
- The deterministic chart snapshot exists and has been reviewed or trusted.
- The configured provider is reachable.
- The expected output schema and safety guardrails are in place.
- The operator is ready to inspect failures and retry manually if needed.

For local OAuth specifically, `ai` also assumes:

- The developer/admin has completed `codex login` or `codex login --device-auth`.
- The local OpenAI-compatible endpoint is running at `http://127.0.0.1:10531/v1`.
- `~/.codex/auth.json` remains outside the repo and outside deployment artifacts.

## Early Manual Workflow

1. Confirm payment state before generation. Only orders marked paid are eligible.
2. Generate or inspect the deterministic Life Map snapshot.
3. Confirm the snapshot has the expected profile facts, D1 foundation, KP/Bhava Chalit shifts, dasha timing, D9/D10 summary, and Jaimini indicators.
4. Set `COMMERCIAL_READING_MODE=ai` only for the manual generation run.
5. Confirm the local provider id is `openai_oauth` and the base URL is `http://127.0.0.1:10531/v1`.
6. Generate the reading.
7. Review the stored reading before customer delivery, especially factual claims, tone, safety language, and locale.
8. If the AI call fails or the content is not acceptable, retry once after checking the failure reason. If it still fails, use deterministic output or perform manual admin correction.
9. Leave the order in a clear terminal state: `complete` for delivered content or `failed` with enough internal context to retry safely.

## Failure And Retry Guidance

Common local failures:

- Codex is not logged in.
- The local provider endpoint is not running.
- The local OAuth session expired.
- The model returns malformed JSON or incomplete sections.
- The provider times out or rate-limits the request.

Response:

- Do not mark an unpaid order as eligible just to retry.
- Do not create multiple customer-visible readings for the same paid order.
- Preserve the original deterministic snapshot for every retry.
- Retry from the same snapshot so chart facts do not drift.
- Prefer one controlled retry before falling back to deterministic/manual handling.
- Record enough internal context to explain the failure without exposing secrets.

When content is generated but questionable:

- Do not deliver it automatically.
- Check that it did not invent chart facts.
- Check that it avoided medical, legal, financial, fatalistic, or fear-based claims.
- Check that the output language matches the order locale.
- Regenerate only through an admin-controlled path and keep the stored customer reading stable once accepted.

## Production Migration

Before regular paid volume or around `20` readings/day, migrate away from local OAuth-assisted generation.

Production generation should use:

- Official server-side OpenAI API key authentication.
- A production secret such as `OPENAI_API_KEY`, stored only in the deployment secret manager.
- Durable storage for orders, snapshots, generated readings, exports, and provider metadata.
- Idempotent generation keyed by order/reading id so repeated webhooks or retries do not double-generate.
- A queue or job runner for long model calls instead of synchronous webhook work.
- Structured retries with backoff, timeout handling, and clear failed states.
- Error reporting that never logs secrets or full sensitive auth material.
- Tests for payment gating, idempotency, fallback behavior, malformed model output, and stored-reading stability.
- A manual admin fallback path for failed or questionable AI generations.

Production payment flow rule:

- Stripe webhook confirms payment.
- Backend creates or unlocks a generation job idempotently.
- Worker loads the immutable deterministic snapshot.
- Worker calls the official OpenAI API using server-side credentials.
- Worker validates/parses the response.
- Worker stores the accepted reading.
- Customer views only stored content.

Do not call a local `127.0.0.1` OAuth endpoint from production. Do not deploy `~/.codex/auth.json`. Do not make customer delivery depend on a developer being logged into Codex.

## Operational Checklist

Before local AI generation:

- Payment is confirmed.
- Order locale is correct.
- Deterministic snapshot exists.
- `COMMERCIAL_READING_MODE=ai` is intentional for this run.
- `openai_oauth` is selected only for local manual/admin use.
- `http://127.0.0.1:10531/v1` is reachable from the machine running the generation.
- Codex login is current.
- No secrets are committed, printed, or copied into docs/issues/logs.

Before customer delivery:

- Stored reading exists and is tied to the correct order/profile.
- Section structure is complete.
- Language matches the purchased locale.
- Factual statements are supported by the snapshot.
- Safety rules are respected.
- The deterministic fallback remains available if AI output is rejected.

Before production scale:

- Official OpenAI API key is configured server-side.
- Local OAuth provider is disabled for production paid flow.
- Durable storage and backups are in place.
- Generation is idempotent.
- Retry and failed-state handling are tested.
- Manual fallback/admin review is available.
- QA covers paid gate, single-generation behavior, malformed AI output, and stored-content rendering.
