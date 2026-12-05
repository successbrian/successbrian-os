# CRM-lite Architecture (2026-09-16)

Deep-research result for how successbrian-os provides contact/CRM-lite without replacing full CRMs.

## Scoping contract (what lightweight CRMs actually do)

Streak / Folk / monday-lite / Notion-CRM / Airtable-CRM converge on 5-7 surfaces and delegate the rest:
- canonical contact record (identity fields)
- tags/categories
- stage/status per relationship
- notes per contact
- tasks/follow-ups with due dates
- activity timeline (aggregates the above)

They deliberately DELEGATE: deep automation, email marketing sequences, analytics dashboards, billing.

## Own natively (built on Person/Stream/Membership)

- Person: canonical identity (name, email, phone, address, city/state). Deduped by identity resolution (key on name+city+state, never name alone). Single source of truth for "who is this person."
- Stream: user-defined type/domain ("coaching client", "MLM distributor", "vendor"). A relationship CATEGORY, not a data copy.
- Membership: a person's link to ONE Stream, carrying stream-specific state — stage/status, tags, notes, tasks/follow-ups with due dates, created_at (activity timeline entry).

## Delegate via integration (system of record stays external)

- Full CRM (deals, lead scoring, sequences): ContactFlowCRM / HubSpot / Pipedrive. SBOS holds a lightweight MIRROR only.
- Billing: Stripe — system of record for payment/subscription. SBOS reads payment state via webhooks to update Membership status; never stores cards, never computes billing.
- Scheduling: Calendly / Google Calendar — webhook on session-confirmed updates Membership's next-session + logs the session.
- Email delivery: SES — SBOS logs "an email was sent" (activity entry) but delegates delivery.

## Integration mechanism (config-driven, NOT hardcoded connectors)

- Webhook ingestion: unified endpoint; payloads normalized into a standard envelope (source, event_type, timestamp, entity_id) before routing.
- API sync (pull): periodic polling for state tools don't push (e.g. full Stripe subscription status). Configurable intervals.
- Field-mapping config: per-connector YAML/JSON mapping external field names → Person/Stream/Membership fields. User-editable, not code. New connector = new config file.
- Sync direction: per connector, explicit — inbound (external→SBOS), outbound (SBOS→external), bidirectional. Defaults: inbound for full CRMs (they are record), bidirectional for utilities like Stripe.

## Coaching-program layer reuses the same primitives (no new entity)

- A coaching client = a Person with a Membership in a "coaching" Stream. No separate table, no duplication.
- Session data lives in Calendly (system of record) + a summary in Membership (next_session_date, last_session_date). Calendly webhook updates both.
- Deliverables/check-ins = Membership notes or child records (description, due date, status, linked session). Coaching Membership has full note/task support.
- Progress tracking = Membership notes + tags (e.g. "milestone-3"); richer tracking stays inside Membership as structured note types.
- Light billing = Stripe Checkout/Subscriptions; webhook on success sets Membership "active", on failure sets "payment-pending" + creates a follow-up task.

## Privacy flags

KEEP PRIVATE: ContactFlowCRM-specific schemas, connector configs, vendor field-mapping examples, Stripe account IDs / webhook secrets, actual coaching client data.
GENERALIZABLE (ship): Person/Stream/Membership model, webhook-ingestion pattern, field-mapping-config approach, coaching-program architecture.
