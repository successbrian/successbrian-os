# SBOS Intel Routing Layer (os_router / os_vp_agents / os_routing_rules)

Populated Aug 21 2026 by Altair. This is the routing backbone of the daily
learning loop — how incoming intel gets routed to the right agent. Distinct from
`sbos-routing` (which is *task* routing via `public.action_items` + Brian
notification windows). This layer routes *intel* (pricing signals, market
signals, health alerts) to *agents*.

## Tables (all in `ecosystem_central`, schema `altair`)

| Table | Purpose | Key columns |
|-------|---------|-------------|
| `os_vp_agents` | Agent registry | `agent_name`, `agent_type` (vp/executor), `intel_types text[]`, `specialty`, `active` — UNIQUE(ecosystem, agent_name) |
| `os_router` | intel_type → agent map | `intel_type`, `target_agent`, `target_ecosystem`, `routing_rule`, `active` |
| `os_routing_rules` | Same, with urgency | `intel_type`, `target_agent`, `urgency` (routine/important/critical), UNIQUE(ecosystem, intel_type) |
| `os_ingester` | Raw intel intake queue | `source_agent`, `intel_type`, `payload jsonb`, `processed`, `review_queue` — 948 rows as of Aug 21 |
| `os_review_queue` | Human/Altair review queue | `source_agent`, `intel_summary`, `payload jsonb`, `reviewed`, `assigned_to` |
| `os_agent_status` | Agent liveness | `agent_name`, `status`, `last_seen` — UNIQUE(ecosystem, agent_name) |
| `os_task_hashes` | Intel dedup | `task_hash`, `task_type` — UNIQUE(ecosystem, task_hash) |
| `intel_hashes` | URL/content dedup | `hash_id`, `source_url`, `content_hash` — UNIQUE(content_hash) |

## Current registry (10 agents, populated Aug 21)

vp: altair (infrastructure/hardware/network/db/model_fleet), meghan
(ceo_budget/orchestration/revenue_goals), lyra (health/reliability), dealsdesk
(pricing/sourcing/arbitrage), oliabo-lead (market_signal/campaign/lead_quality).
executor: content-factory, vera (enrichment/holehe/maigret), real-estate-lead,
mavity, analytics-specialist.

## Current routing rules (10)

pricing_intel→dealsdesk (important), market_signal→oliabo-lead (important),
content_opportunity→content-factory, infrastructure_issue→altair (critical),
hardware_sourcing→dealsdesk, health_alert→lyra (critical), enrichment_intel→vera,
revenue_goal→meghan, arbitrage_opportunity→dealsdesk, lead_quality→oliabo-lead.

## The 5-stage daily learning loop (design)

1. INGEST — scrapers/agents dump into `os_ingester`, dedup via `intel_hashes`/`os_task_hashes`.
2. ROUTE — `os_router` maps intel_type → target_agent.
3. INVESTIGATE — agent routes to right model (Penny/Morpheus/Prometheus/Nemotron per model-fleet); asks "what do I know" (query intelligence_tracker + AnythingLLM) vs "what do I need".
4. QUESTION OR DECIDE — can't answer → INSERT `altair.question_engine` (target=altair/brian); can answer → INSERT `intelligence_tracker` (+confidence) and, if price, `sale_intelligence`/`price_reference`.
5. ESCALATE — pricing accelerator pushes high-value findings to `knowledge_bridge` (target=altair, urgency=important).

## Pricing Accelerator (deployed Aug 21)

`/home/successbrian/scripts/pricing_accelerator.py` (also copied to
`~/.hermes/scripts/pricing_accelerator.py` for the cron). Sweeps
`altair.opportunity_mine` for `status='new' AND gross_profit >= 300`, pushes
unreported rows to `altair.knowledge_bridge` (sender='pricing-accelerator',
target='altair', urgency='important'), idempotent via subject marker
`pricing:opportunity:<id>`. Cron `SBOS Pricing Accelerator` (no_agent script) at
0 8,14,20 * * *.

## Key open-loop symptom (why this matters)

As of Aug 21: `question_engine` 300 unanswered / 1 answered (write-only sink);
`knowledge_bridge` 8,720 rows; `os_router` was EMPTY (0 rows) before this
session. The loop was open: intel ingested but nothing routed or answered.
Populating the router + registry + accelerator closes the pricing/decision path.
Still open: a "question resolver" cron to answer the 300 backlogged questions.

## Pitfalls

- `os_vp_agents` / `os_router` / `os_routing_rules` are `altair`-schema, owned by
  `altair` role — INSERT requires `sudo -u postgres psql` (peer auth blocks the
  `altair` role over socket as `successbrian`).
- `os_router` and `os_routing_rules` BOTH map intel_type→agent. Keep them in sync
  (router = rule + urgency). Only `os_routing_rules` has the UNIQUE constraint.
- Do NOT confuse with `sbos-routing` (task routing, action_items) — same
  "routing" word, different subsystem.
