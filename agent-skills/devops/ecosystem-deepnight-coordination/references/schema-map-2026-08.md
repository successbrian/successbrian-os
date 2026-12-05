# Schema Map — Verified Aug 14 2026

PostgreSQL on K11-Alpha (localhost:5432, user `successbrian`). Canonical DB is
`ecosystem_central` (NOT `leads_db` — that was dropped). Enrichment data lives in
`people_unified`. This inventory was verified live on Aug 14 2026 — trust it over
older SKILL.md references.

## Databases (verified)

`ecosystem_central`, `people_unified`, `altair`, `enrichment`, `lead_scraper`,
`business_intelligence`, `contact_management`, `event_intel`, `intel_hub_prod`,
`anythingllm`, `goal_system`, `cryptostreemz`, `email_analytics`.

## ecosystem_central — key tables

### `altair` schema
| Table | Purpose | Key columns |
|---|---|---|
| `agent_dreams` | session-end dreams | agent_name, dream_type, summary, details, metrics (jsonb), created_at |
| `knowledge_bridge` | agent→agent KB | sender, target, subject, body, urgency (routine/important/critical), read_at |
| `question_engine` | open questions | — |
| `opportunity_mine` | mined money opportunities | product_title, units_available, unit_cost, unit_market_value, gross_profit, status, assigned_to |
| `subscription_list` | who-reads-whom | — |

### `successbrian_os` schema (operational backbone)
| Table | Purpose | Key columns |
|---|---|---|
| `outbox` | universal message bus | source_agent, message_type, target_agent, subject, body, priority, delivered_at |
| `logs` | centralized logging (was `altair.system_logs`) | source_agent, log_level, component, message, details (jsonb) |
| `tasks` | task queue (was `altair.dev_tasks`) | assigned_to, assigned_by, title, description, priority, status, completed_at |

### Deals tables (`altair.marketplace_listings` is GONE)
- `dealsdesk.*` — `deal_pipeline`, `flip_archive`, `daily_deal_metrics`, `supplier_inventory`, `inventory_gaps`
- `public.*` — `flip_pipeline_deals`, `flip_deals`, `deal_desk_flips`, `flip_ledger`, `flip_customers`, `completed_flips`, `benchmark_listings`, `component_market_pricing`, etc.
- `altair.opportunity_mine` — the mined opportunity list (has `gross_profit`, `unit_cost`, `unit_market_value`).

## people_unified — enrichment
- `people.people` — 206M rows. Partial index `idx_people_msv_date_notnull` on `msv_date`.
- `people.tasks` — task queues; `task_type IN ('msv_lookup','msv_enrich','holehe_enrich','vera_enrich','tt_enrich','enrich','qwen2.5_task')`.

## GONE (do NOT reference — will error)
- `altair.dev_tasks` → `successbrian_os.tasks`
- `altair.system_logs` → `successbrian_os.logs`
- `altair.marketplace_listings` → dealsdesk/public/opportunity_mine
- `altair.hardware_prices` / `altair.hardware_price_history` → `altair.price_history_archive` (partial)
- `knowledge_bridge.to_agent` / `status` → columns are `target` / `urgency`

## Diagnostic queries (fast, index-safe)

```sql
-- Real MSV throughput — source of truth is people.people.msv_date, NOT msv_lookup queue
SELECT COUNT(*) FROM people.people
WHERE msv_date IS NOT NULL AND msv_date > NOW() - INTERVAL '1 hour';

-- NEVER: COUNT(*) FILTER (WHERE msv_date IS NOT NULL) on people.people
--   → the FILTER clause does NOT restrict the scan → 206M-row seq scan (~85s).
-- Always use a bounded WHERE clause to hit idx_people_msv_date_notnull (~5s).

-- Enrichment throughput by task_type (last 24h)
SELECT task_type, status, COUNT(*) FROM people.tasks
WHERE created_at > NOW() - INTERVAL '24 hours'
GROUP BY 1,2 ORDER BY 1,2;

-- Outbox delivery health (delivered_at is the delivery signal)
SELECT COUNT(*) FILTER (WHERE delivered_at IS NOT NULL) AS delivered,
       COUNT(*) AS total
FROM successbrian_os.outbox WHERE created_at > NOW() - INTERVAL '1 hour';
```

## Gateway census (Aug 14 2026)
- ~30 bare `gateway run --replace` processes (cascade), bulk launched Wed Aug 12 00:36, stragglers Aug 10-11.
- `hermes-gateway-altair.service` and `telegram-router.service` are MASKED (intentionally disabled).
- The real managed gateways are the systemd `hermes-gateway-*.service` units (all `active running`).
- Cleanup pattern (NOT done at 3am — risk of killing a live agent gateway): kill all bare `gateway run --replace` procs, wait 70s for Telegram lock release, restart ONE gateway without the Telegram platform. See `altair-telegram-bridge` skill.
