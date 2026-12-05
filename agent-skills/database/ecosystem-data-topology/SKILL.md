---
name: ecosystem-data-topology
description: "Locate SBOS data across ecosystem DBs + schema constraints."
version: 1.2.1
author: Altair / SuccessBrianOS
license: MIT
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Ecosystem Data Topology — where SBOS data lives

## When to use
- Before creating/querying SBOS initiatives, goals, agents, action items, or content/SEO data.
- When a table you expect in the `altair` database isn't there (it likely moved).
- When an INSERT fails on a constraint you didn't know existed.
- When looking for monitoring/pipeline tables (production_hourly, pipeline_throughput, pipeline_health, velocity_events, monitoring_system_health) — these live in `ecosystem_central`, NOT `altair`.
- When looking for Oliabo pipeline/closing data — these live in `people_unified`, NOT `altair` or `ecosystem_central`.
- When looking for enrichment task queue (`people.tasks`) — lives in `people_unified`, NOT `altair`.

## The key fact (verified 2026-09-17)
The SBOS initiative/goal system is NOT in `public.initiatives` / `public.goals` in the `altair`
database — those tables don't exist there anymore. The system is split across MULTIPLE databases.
Connect per-DB; do not assume one database holds everything.

## Databases and what lives where
| DB | Schema | Key tables | Notes |
|---|---|---|---|
| `altair` | `public` | second_brain, reference_data, agent_dreams, knowledge_bridge, key_players, action_items, brian_decisions, issues | Altair's knowledge + CRM + actions |
| `altair` | `ecosystem` | agents, content_items, income_streams, income_stream_goals, intel_targets, projects, tasks, revenue, spend | Agent registry (`agents`) + income/tasks |
| `ecosystem_central` | `public` | initiatives, brian_goals, brian_goal_progress, action_items, seo_keyword_targets, seo_keyword_performance, keyword_inventory, blog_keywords, competitor_content, content_* (~30 tables), affiliate_optimization | SBOS initiatives/goals + content/SEO/affiliate layer |
| `goal_system` | `public` | goals, daily_actions | permission-denied for `successbrian` (as of 2026-09-17) |
| `sb_os` | `public` | goals, projects, tasks, task_dependencies, project_modules, project_threads | permission-denied for `successbrian` (as of 2026-09-17) |
| `people_unified` | `public` | oliabo_leads, oliabo_events, oliabo_edina_leads, oliabo_finances, oliabo_social, oliabo_content, **people** (person records), **people.tasks** (enrichment task queue) | Oliabo pipeline/closing data + people records + enrichment task queue. The enrichment-service-monitor queries `people.tasks` for pending `vera_enrich` tasks. |

Rule: initiatives + goals + content/SEO → `ecosystem_central`. Agent registry → `altair.ecosystem.agents`.
Knowledge/CRM/actions → `altair.public`. Avoid `goal_system` / `sb_os` unless permission is granted.
Oliabo pipeline → `people_unified`. Enrichment tasks (`people.tasks`) → `people_unified`.

## initiatives (ecosystem_central)
- `id` is NOT auto-increment — `SELECT max(id) FROM initiatives` then +1.
- Columns: name, description, type (ongoing|finite), status (active|planning|archived|...),
  priority (critical|high|medium|low), lead_agent, created_by, stream_name, budget_amount,
  budget_spent, budget_period, currency, graph_node_id, target_date, progress_pct, success_metrics.
- 33+ initiatives as of 2026-09-17; notable: #24 Content Factory, #26 Affiliate Integration,
  #32 Public Visibility, #35 SEO Research Workstream.

## brian_goals (ecosystem_central) — the INSERT gotchas
- `goal_slug` NOT NULL → generate a lowercase-hyphen slug or you hit NotNullViolation.
- `category` CHECK constraint → ONLY these values: skill_learning, health, income, technical,
  creative, business, language, personal. Values like 'seo' / 'affiliate' / 'infrastructure' /
  'integration' raise CheckViolation. Map: business tasks → business, money → income,
  infra/code → technical, content → creative.
- Link to an initiative via `initiative_id`; optional `parent_goal_id` for hierarchy.

## agents (altair.ecosystem.agents)
- Register a new workstream agent here. Columns: name, role (ceo|vp|director|specialist|worker),
  title, reports_to_id (1=CEO), scope (text[]), authority_level, status, capabilities (json),
  daily_capacity_hours.
- Example (SEO, 2026-09-17): name='seo-scout', role='vp', reports_to_id=1, scope=
  '{seo,keyword_research,content_discovery,affiliate_matching,serp_analysis,...}'.

## Monitoring & Pipeline Tables (added 2026-09-17)

The ecosystem runs several monitoring tables that don't fit neatly into the main knowledge or initiative layers. They are split across databases with **different schemas**:

| Table | Database | Schema | Key Columns | Notes |
|---|---|---|---|---|
| `monitoring_system_health` | `altair` | `public` | id, check_name, status, **details (JSONB)**, checked_at | Altair's own health log — JSONB details field, no system_name/value/threshold columns |
| `monitoring_system_health` | `ecosystem_central` | `public` | id, **system_name**, check_name, status, **value, threshold, message**, checked_at | Ecosystem version — DIFFERENT SCHEMA from altair's. Do not assume columns match. |
| `production_hourly` | `ecosystem_central` | `public` | id, pipeline_name, **hour_bucket**, metric_name, metric_value, metric_unit, is_rate, recorded_at | Column is `hour_bucket` NOT `hour_start`; timestamp is `recorded_at` NOT `created_at` |
| `pipeline_throughput` | `ecosystem_central` | `public` | id, snapshot_at, pipeline_name, pending_count, in_progress_count, daily_target, hourly_actual_last1h, on_track | Timestamp is `snapshot_at` NOT `created_at` |
| `pipeline_health` | `ecosystem_central` | `public` | **check_time** (not timestamp with tz!), period, total_new_names, sources_active, sources_error, alert_triggered, alert_reason | No `status` column; uses `check_time` (timestamp WITHOUT time zone) not `checked_at` |
| `velocity_events` | `ecosystem_central` | `public` | id, stream, event_type, entity_id, entity_type, **timestamp** (not created_at), metadata (JSONB), revenue_usd, cost_usd, agent_source, created_at | Has both `timestamp` and `created_at`; use `timestamp` for event time |
| `system_health_checks` | `altair` | `altair` | id, check_name, status, details (JSONB), created_at | Older health log in altair schema |

**Critical gotcha**: `monitoring_system_health` exists in BOTH databases with **different column names**. Querying `system_name` or `value` in `altair` (or `details` in `ecosystem_central`) will fail. Check which DB you're in before writing.

**Staleness thresholds**: velocity_events should be <30 days old; monitoring_system_health entries should be <30 minutes. Both are frequently stale in this ecosystem — check freshness as part of any health assessment.

## Monitoring Table Schemas
See `references/monitoring-table-schemas.md` for column shapes of all monitoring/pipeline tables across databases (verified 2026-09-17).

## Oliabo Data Tables (people_unified)
Oliabo pipeline/closing data lives in `people_unified`, NOT `altair` or `ecosystem_central`.

| Table | Key Columns | Notes |
|---|---|---|
| `oliabo_leads` | id, city, full_name, email, phone, location_city, location_state, source, source_url, notes, search_keywords, status, quality_score, metadata (jsonb), discovered_at, last_processed_by, msv_data (jsonb), enriched_at, msv_phones, msv_relatives, msv_addresses, msv_error | `status` (NOT `stage`) — values: 'new', contacted, replied, etc. `quality_score` defaults 50. |
| `oliabo_events` | id, name, event_date (DATE type), metro, registrations, status, created_at | `event_date` NOT `event_time`. No `event_type` or `lead_id` columns. |
| `oliabo_finances` | id, transaction_type, category, amount, description, transaction_date, created_at | Was empty as of 2026-09-17. |
| `oliabo_edina_leads` | (check schema live) | Subset for Edina MN leads. |
| `oliabo_social` | (check schema live) | Social engagement data. |
| `oliabo_content` | (check schema live) | Content pipeline data. |

**Gotcha**: `oliabo_leads` has NO `stage`, `enrichment_state`, or `updated_at` columns. Use `status` for funnel stage, `discovered_at` for age, `msv_data` (jsonb) for enrichment state. Always run `\d oliabo_leads` and `\d oliabo_events` before querying — column names differ from what other SBOS tables use.

See `references/oliabo-schema.md` for verified column shapes.

## Verification
Run `scripts/verify-pipeline-health.sh` after pipeline health checks to confirm all write paths (DB inserts, A2A, knowledge bridge, daily note).
Run `scripts/check-dealsdesk-freshness.sh` to verify DealsDesk data is flowing (outbox activity, listing freshness, undelivered messages).

## Scan Table Discovery
When a scan prompt names tables that don't exist, use the table discovery pattern and script:
- Pattern: list all tables across all schemas → match by column shape → check recency → flag stale sources
- Script: `scripts/discover-scan-tables.sh` — pass keywords, get matching tables + schema inventory
- See `references/scan-table-discovery.md` for the full procedure
- **Known mappings (Sep 19 2026)**: `marketplace_listings` → `public.opportunity_mine`; `deal_pipeline` → `public.opportunity_mine` (status field); `crypto_intel_log` → `altair.mlm_companies`; assets → `ecosystem.assets`; content_ideas → `public.content_ideas`
- **Verified Sep 20 2026**: Same mappings confirmed live. Revenue scan hit 3 "relation does not exist" errors before mapping (marketplace_listings, deal_pipeline, crypto_intel_log are SCAN NAMES, not real tables). See `references/revenue-scan-table-mappings.md`. Also: STALE data looks like empty data — always check `MAX(updated_at)` before reporting "no data". `altair.mlm_companies` and `ecosystem.intel_targets` were 38 days stale as of Sep 20 — report as SCOUTING GAP, not "no findings".

> **⚠️ PITFALL — Table-not-found is a discovery trigger, NOT an error to abandon.** When a scan target returns "relation does not exist", the scan uses CONVENTIONAL names (marketplace_listings, deal_pipeline, crypto_intel_log) but the ecosystem stores data in FUNCTIONAL tables (opportunity_mine, mlm_companies). NEVER assume names are wrong and stop. Map by column shape instead. See `references/revenue-scan-table-mappings.md`.

## Cross-Database Queries

PostgreSQL does **not** support cross-database references. Queries like
`ecosystem_central.public.successbrian_outbox` from the `altair` database fail with:
```
ERROR:  cross-database references are not implemented
```
**Fix:** Connect directly to the database that hosts the table. See
`references/cross-database-queries.md` for the full pattern and a current
map of which tables live in which databases.

## Connection
- `psql -h /var/run/postgresql -U successbrian -d ecosystem_central`  (initiatives/goals/content, monitoring tables, pipeline tables)
- `psql -h /var/run/postgresql -U successbrian -d altair`  (second_brain/reference_data/agents, monitoring_system_health with JSONB details)
- `psql -h /var/run/postgresql -U successbrian -d people_unified`  (oliabo_leads, oliabo_events, oliabo_edina_leads, oliabo_finances, oliabo_social, oliabo_content)

## DealsDesk Data Layer

DealsDesk data spans multiple schemas and the timestamp column name varies per table — always check schema before querying.

| Table | Schema | Key Columns | Timestamp Column | Notes |
|---|---|---|---|---|
| `marketplace_listings` | `public` | id, source, source_id, title, price, url, status, created_at, updated_at, scraped_at, ai_processed, ai_processed_at, flip_score | `scraped_at` (NOT created_at for freshness checks) | 40K+ records; daily scrape cycle (last update ~00:00). Main DealsDesk listing store. |
| `raw_listings` | `public` | id, source_platform, source_url, raw_title, raw_description, raw_price, extracted_specs (jsonb), normalized_specs (jsonb), price_usd, condition_grade, platform_category, ingested_at, processed, processing_error, deal_id | `ingested_at` (NOT created_at) | Raw eBay scrape data. Stale — last ingest Aug 13 (Sep 19). May indicate scraper issue. |
| `deals` | `public` | id, source, source_id, title, description, deal_type, status, created_at | `created_at` | Empty as of Sep 19 (0 records). Deal outcomes land in `deal_pipeline`. |
| `deal_pipeline` | `public` | id, source, agent, item_id, title, stage, tier, buy_price, sell_price, target_price, metadata (jsonb), created_at, updated_at | `created_at` | Active deals. Grades: Good Deal, Steal, Insane. Status: DISCOVERED, GRADED, INSPECTED, etc. |
| `deal_desk_intelligence` | `dealsdesk` | id, source, category, title, description, url, published_at, scraped_at | `scraped_at` | Intelligence/analysis records. |
| `seller_listing_history` | `dealsdesk` | id, seller, title, url, category, score, buy_price, sell_price, condition, specs (jsonb), scraped_at | `scraped_at` | Historical seller data (Jul+). |
| `daily_deal_metrics` | `dealsdesk` | id, date, new_finds, total_finds, steals, insanes, scans | date column | Aggregated daily metrics. |
| `flip_listings` | `public` | ... | varies | Flipped/arbitrage listings. |
| `hardware_listings` | `public` | ... | varies | Hardware-specific listings. |
| `deal_evaluations` | `dealsdesk` | ... | varies | Evaluation records. |

**Column warning**: DealsDesk tables use INCONSISTENT timestamp column names:
- `marketplace_listings` → `scraped_at`
- `raw_listings` → `ingested_at`
- `deal_pipeline` → `created_at`
- `deals` → `created_at`
- `deal_desk_intelligence` → `scraped_at`
- `seller_listing_history` → `scraped_at`

Always check columns via `\d <table>` or `information_schema.columns` before querying freshness. NEVER assume `created_at` exists.

## DealsDesk Outbox (successbrian_outbox)
The `successbrian_outbox` table lives in `ecosystem_central`, NOT `altair`. Cross-database queries fail with `ERROR: cross-database references are not implemented`. Connect directly:
```sql
psql -h /var/run/postgresql -U successbrian -d ecosystem_central -t -A -c "SELECT ... FROM public.successbrian_outbox ..."
```
Key columns: id, agent, message_text, urls, priority, telegram_message_id, telegram_chat_id, created_at.
- `telegram_message_id IS NULL` = undelivered; `NOT NULL` = delivered. Also watch for `telegram_message_id = -1` (delivery failed/lost — see pitfall 13 in `postgres-operational-patterns`).
- Agent names use hyphenated form: `meghan-alpha` (NOT `meghan` — querying `agent='meghan'` returns 4 cron prompt entries, not the agent's output). Real agents: altair, dealsdesk, meghan-alpha, oliabo-lead. See pitfall 13 in `postgres-operational-patterns`.

## Scan-First Table Discovery (VERIFIED 2026-09-19)

When a scan prompt names tables that don't exist (e.g., `marketplace_listings`, `deal_pipeline`, `crypto_intel_log`), **do NOT assume the names are wrong and give up**. The ecosystem uses functional table names that differ from scan-prompt conventions. Follow this discovery sequence:

1. **List all tables** across all accessible schemas:
   ```sql
   SELECT schema_name FROM information_schema.schemata WHERE schema_name NOT IN ('information_schema','pg_catalog');
   -- Then: SELECT table_name FROM information_schema.tables WHERE table_schema = '<schema>';
   ```
2. **Map by column shape**, not name. Match on what the data looks like:
   - Arbitrage/marketplace listings → `public.opportunity_mine` (has `source_agent`, `potential_value`, `metadata` JSONB with buy_each/multiple/margin)
   - MLM companies → `altair.mlm_companies` (has `scam_type`, `behindmlm_url`, `status`)
   - Revenue → `ecosystem.revenue` (has `amount_usd`, `revenue_date`, `recurrence`)
   - Content ideas → `public.content_ideas` (has `seo_score`, `blog_lead_score`, `revenue_tier`)
3. **Check recency** via `MAX(created_at)` on the discovered table BEFORE building the full scan. If data is stale (e.g., crypto_intel_log equivalent is 37+ days old), flag it as a SCOUTING GAP.

### Known name→location mappings (as of Sep 20 2026)
| Scan prompt name | Actual table | Schema |
|---|---|---|
| marketplace_listings | opportunity_mine | public |
| deal_pipeline | opportunity_mine (status field) | public |
| crypto_intel_log | altair.mlm_companies | altair |
| assets/inventory | ecosystem.assets | ecosystem |
| revenue stream tracking | ecosystem.revenue + ecosystem.income_streams | ecosystem |

> **See also**: `references/revenue-scan-table-mappings.md` for the verified Sep 20 2026 revenue scan mappings, column maps, and stale-data detection patterns.

### altair schema also holds:
| Table | Purpose |
|---|---|
| `altair.content_queue` | Content publishing queue |
| `altair.mlm_distributors` | MLM downline/distributor data |
| `altair.mlm_sources` | MLM source tracking |
| `altair.mini_deep_digs` + `altair.mini_deep_dig_rounds` | Seized/deep research |
| `altair.serendipity_captures` | Serendipity captures |
| `altair.daily_did_it_work` | Daily check-in |
| `altair.dev_tasks` | Dev tasks |