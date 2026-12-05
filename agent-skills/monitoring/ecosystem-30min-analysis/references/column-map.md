# Ecosystem Central Column Map (Verified Sep 17 2026)

Run `\d tablename` BEFORE writing queries — names differ from assumptions.

## successbrian_outbox (ecosystem_central)
- `message_text` (NOT `text`) — the outbox message content column
- `agent` — source agent name
- `priority` — 1=issue, 2=update, 3=question
- `telegram_message_id` — NULL = not yet delivered
- `created_at` — insertion timestamp
- No `status` column — do not filter on it

## deal_pipeline (ecosystem_central)
- `deal_id` — UUID type (NOT integer)
- `id` — integer primary key
- Status enum: GRADED, SCRAPPED, etc.
- Scoring: `dids_score` (numeric), `acquisition_cost`, `estimated_resale`
- Timestamps: `created_at`, `updated_at`
- **NOTE**: Newest deal was Sep 14 2026 — pipeline intake is stale

## deal_desktop_available (ecosystem_central)
- `found_at` — timestamp column (NOT `created_at`)
- Has `purchase_price`, `market_value`, `profit`, `margin_pct`, `score`
- Only 2 records, data from Aug 5 — not actively used

## monitoring_system_health (altair schema in ecosystem_central)
- `checked_at` — timestamp column (NOT `check_time`)
- Shows CRITICAL statuses throughout Sep 17

## system_operations_log (ecosystem_central)
- `timestamp` — column name (NOT `created_at` or `log_time`)
- `subsystem` — source subsystem name
- `action_type` — operation type
- `status` — OK, ERROR, FAILED, info
- `payload` — JSONB details
- 132 entries in last 24h; mostly `info` status

## system_kpis (ecosystem_central)
- `component`, `kpi_name`, `kpi_value`, `kpi_unit`, `measured_at`
- Last measured: Jul 31 2026 — STALE
- Empty `kpi_value` fields — KPIs not being written

## DealsDesk tables (ecosystem_central)
- `dealsdesk_simple_builds` — build configs (node specs)
- `deal_desktop_available` — deal findings (stale)
- `deal_desktop_state` — capital tracking ($200 start, $0 profit, since Aug 5)
- `deals` — EMPTY table (0 rows)
- `deal_pipeline` — 3 entries, newest Sep 14
- `deal_desk_issues` — known problems tracked as huddle items
