# LogiCosmo Life Map Launch Checklist

Use this checklist before opening the paid Life Map flow beyond internal QA.

## 2026-05-07 Railway Smoke Status

- Railway project created and linked: `logicosmo` (`b55f094b-cf16-4133-8cb2-df29f1cbef02`).
- Railway service created and linked: `logicosmo` (`7ee2f37f-356f-43cc-a5a6-6e79fd326590`).
- Public Railway domain generated: `https://logicosmo-production.up.railway.app`.
- Latest deployment status: `SUCCESS`; deploy logs show Uvicorn startup completed on Railway.
- Verified public pages render unauthenticated:
  - `/`
  - `/en`
  - `/pt-BR`
  - `/readings/life-map`
- Production mode is currently deterministic: `COMMERCIAL_READING_MODE=deterministic`.
- Firebase login smoke is blocked until Firebase web/admin variables are added to Railway for this service; deployed login page currently says Firebase auth is not configured.
- Stripe checkout/webhook smoke is blocked until Stripe test variables are added to Railway: `STRIPE_SECRET_KEY` and `STRIPE_WEBHOOK_SECRET`.
- Before real customers: replace the temporary Railway `APP_SESSION_SECRET` with a fresh secret in Railway variables.

## Public Pages

- Confirm `/`, `/en`, `/pt-BR`, and `/readings/life-map` render without auth.
- Confirm pricing copy comes from server-side `reading_products`, not client-side constants.
- Confirm locale switching does not change stored order locale after checkout starts.

## Auth And Profile Ownership

- Create a test user with Firebase login and verify profile CRUD is owner-scoped.
- Confirm another signed-in user cannot fetch, generate, view, export, or list that user's order.
- Confirm admin review uses the admin guard and is not available to customer accounts.

## Stripe Test Mode

- Use Stripe test keys and test webhook signing secret only.
- Confirm Checkout Session creation uses server-side price, currency, order id, and customer locale.
- Confirm verified `checkout.session.completed` marks the order `paid`.
- Confirm every verified Stripe event id is stored in `stripe_webhook_events` before side effects.
- Confirm duplicate `checkout.session.completed` and `checkout.session.expired` deliveries return success but do not repeat state transitions.
- Confirm unverified webhooks, mismatched amounts, mismatched currencies, and expired pending sessions are rejected or cancelled.
- Do not trigger automatic reading generation from Stripe webhooks.

## Payment Gate

- Confirm `pending_payment`, `cancelled`, `refunded`, and unpaid orders cannot generate readings.
- Confirm only a `paid` order can enter customer generation.
- Confirm admin retry also requires a confirmed paid entitlement.
- Confirm completed orders return the existing generated reading and do not overwrite stored content.

## AI And Deterministic Modes

- Confirm default `COMMERCIAL_READING_MODE` is deterministic.
- Confirm AI mode requires an active account provider and returns safe retryable errors when unavailable.
- Confirm AI prompts receive immutable chart context and the selected output locale.
- Confirm deterministic generation remains available as the fallback mode.
- Confirm provider failures do not expose secrets in API responses, templates, logs, exports, or stored customer pages.

## Generated Reading Storage

- Confirm `generated_readings` stores immutable `profile_snapshot_json`, `calculation_snapshot_json`, `jaimini_snapshot_json`, `content_json`, and `content_markdown`.
- Confirm failed AI generation stores a safe failed marker and can be retried by admin.
- Confirm retry updates only non-complete failed/pending records.
- Confirm completed readings remain idempotent and immutable.

## Customer Stored Reading Page

- Confirm `/reading-orders/{order_id}/reading` renders only completed stored customer content.
- Confirm raw profile, calculation, and Jaimini snapshots are not rendered on customer pages.
- Confirm AI-supplied HTML is escaped.
- Confirm customer page access is owner-scoped.

## PDF Export

- Confirm `/reading-orders/{order_id}/reading/export.pdf` exports from stored content only.
- Confirm PDF export does not recalculate chart data or expose raw snapshots.
- Confirm `reading_exports` records format, content type, checksum, and reading id.
- Confirm incomplete, failed, or wrong-owner readings return 404.

## Admin Review

- Confirm `/admin/reading-orders/{order_id}/review` shows stored output, facts, snapshots, status, model, prompt, and template metadata.
- Confirm failed readings show a manual retry control only in admin review.
- Confirm `/admin/reading-orders/{order_id}/retry-generation` is admin-only, paid-gated, and not linked from customer pages.
- Confirm admin retry succeeds after provider recovery and remains idempotent after completion.

## Secret Handling

- Do not print, copy, commit, or expose `.env` values, Stripe secrets, webhook secrets, or AI API keys.
- Store production secrets only in the deployment secret manager.
- Keep provider metadata non-secret: provider name, model name, prompt version, status, and safe error code/message.
- Review logs for accidental exception text before launch.

## Rollback And Fallback

- Roll back AI mode by setting `COMMERCIAL_READING_MODE=deterministic`.
- If Stripe is unhealthy, disable paid entry points and leave existing stored readings available.
- If generation fails after payment, keep the order paid/failed, retry manually from admin, or fulfill with deterministic/manual review.
- Preserve existing completed generated readings during rollback.
## Premium Reading Quality Gate

Before enabling customer-facing AI generation beyond internal/concierge beta:

- Confirm the customer intake/chat answers are captured before checkout and stored with the order.
- Confirm Baseline Grid V2 is present in `calculation_snapshot.baseline_grid_v2` and `ai_context.baseline_grid_v2` for paid Life Map snapshots.
- Confirm Baseline Grid V2 Tier 1 is used as core evidence: Lagna triad, planet condition grid, nakshatra layer, dasha-lord condition, house strengths, and aspect quality.
- Confirm Baseline Grid V2 Tier 2 is used only as topic-specific refinement: Arudha, expanded Jaimini, topic vargas, scored yogas, and transit triggers.
- Confirm Baseline Grid V2 Tier 3 remains cautious/internal unless verified: avasthas, panchanga birth tone, Upagraha guard status, and soft remedial guidance.
- Confirm generated readings use a two-layer architecture: the universal core Life Map frame comes first, and direct intake answers come after that frame.
- Confirm generated readings use intake as focus/context only, not as invented astrology facts or a replacement for the base structure.
- Confirm current Mahadasha, Antardasha, Pratyantardasha, and the next near-term timing period are represented when available.
- Confirm D1, D9, D10, Bhava Chalit/BCC, Jaimini, Mahadasha, Antardasha, Pratyantardasha, Atmakaraka, and Amatyakaraka are explained in plain language near first use.
- Confirm the generation flow uses staged prompting or an equivalent quality-review pass before storing the customer artifact.
- Confirm `practical_guidance` directly answers the customer's stated intake focus after the core reading is already complete.
- Confirm no private assumptions or biographical claims are added unless supplied by chart facts or client intake.

