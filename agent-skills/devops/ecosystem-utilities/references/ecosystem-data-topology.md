# Ecosystem Data Topology — Local vs Remote Postgres (verified Aug 13, 2026)

Two Postgres hosts serve the ecosystem. The revenue-scan cron's tables are **split between them** — a frequent source of "table not found" confusion. Always check BOTH hosts before concluding a table doesn't exist.

## Local — 127.0.0.1:5432 (role `memory_writer`)
Auth: `psql -h 127.0.0.1 -U memory_writer -d <db>` (TCP + `~/.pgpass`). Peer auth fails for `postgres`/`altair` roles — always pass `-h 127.0.0.1`.
Databases: `ecosystem_central`, `people_unified`, `lead_scraper`, `sb_os`, `altair`, `cryptostreemz`, `intel_hub_prod`, `business_intelligence`, `event_intel`, `enrichment`, `email_analytics`, `goal_system`, `llm_trainer`, `oliabo_db`, `contact_management`, `anythingllm`, `postgres`.

Key tables (local `ecosystem_central`):
- `public.marketplace_listings` — mirror of the remote table (same schema; `deal_tier`, `deal_score`, `flip_score`, `discount_pct`).
- `public.grading_queue` / `grading_results` / `grading_nodes` — the DIDS grading engine schema.
- `public.deals` (CRM deals — often empty), `public.flip_pipeline_deals`, `flip_pipeline_seen_deals`.
- `altair.knowledge_bridge` — the knowledge bridge agents read/write (see below).
- `altair.content_queue` — landing-page funnel content (NOT the revenue-scan "content_ideas").

## Remote — 100.118.53.47:5432 (role `successbrian`) — Tailscale
Auth: `psql -h 100.118.53.47 -U successbrian -d <db>` (password in `~/.pgpass`). `leads_db` does **not** exist here.
Databases: `ecosystem_central`, `people_unified`.

Key tables (remote `ecosystem_central`) — **REVENUE-SCAN SOURCES**:
- `public.deal_pipeline` — `status` enum DISCOVERED/GRADED; `dids_score` (the "Buy Score"); `acquisition_cost`, `estimated_resale`, `tier`, `metadata`.
- `dealsdesk.deal_pipeline` — secondary copy.
- `public.crypto_intel_log` — `intel_type` CHECK enum: `new_launch`, `collapse_warning`, `exit_scam`, `reboot`, `arrest`, `fraud_warning`, `regulatory_action`, `promoter_activity`, `wallet_movement`, `social_signal`, `competitor_intel`, `general`; `severity` info/warning/critical.
- `public.crypto_scout_runs`, `crypto_projects`, `crypto_influencers`, `crypto_project_influencers`.
- `public.keyword_inventory` — `phrase`, `estimated_volume`, `opportunity_score`, `status` (discovered/winning/ready_to_draft), `discovered_at`.
- `altair.content_ideas` — the revenue-scan "content_ideas" (`status` pending_review).
- `public.seo_keyword_targets`, `research_keyword_gaps`, `blog_keywords`.

Key tables (remote `people_unified`):
- `people.mlm_affiliations` — the "mlm_companies" source (`company`, `person_id`, `is_current`, `date_joined`, `date_left`).
- `public.content_ideas`, `lead_discovery.keywords`.

## Task-template name → actual table map
| Prompt name | Actual table | Host |
|---|---|---|
| `marketplace_listings` | `public.marketplace_listings` | local AND remote (mirror) |
| `deal_pipeline` | `public.deal_pipeline` | remote |
| `crypto_intel_log` | `public.crypto_intel_log` | remote |
| `altair.mlm_companies` | `people.mlm_affiliations` | remote `people_unified` |
| `content_ideas` | `altair.content_ideas` | remote `ecosystem_central` |
| "Buy Score > 200%" | `dids_score > 200` in `deal_pipeline` | remote |

## knowledge_bridge push (revenue-scan output)
Table `altair.knowledge_bridge` (local `ecosystem_central`, owner `postgres`). Columns: `sender`, `target`, `subject`, `body`, `urgency`, `created_at`, `read_at`. Urgency CHECK: `routine`/`important`/`critical`. `memory_writer` has INSERT+SELECT.
Pattern (target `all` for cross-agent visibility):
```sql
INSERT INTO altair.knowledge_bridge (sender, target, subject, body, urgency)
VALUES ('altair','all','<emoji subject>','What changed / Revenue potential / Action needed','important');
```

## DIDS grading semantics
- `dids_score` = "Buy Score" (grading_engine.py formula: `(ebay_median / asking) × condition × liquidity × …multipliers`). `dids_score > 200` = "Buy Score > 200%".
- `deal_pipeline.status`: DISCOVERED → GRADED (default DISCOVERED).
- ⚠️ `dids_score > 200` deals are frequently **ratio-inflated junk** (small-dollar items: speakers, heatsinks, wifi cards, "$5 RTX 3090" typos) — the score is a resale/acquisition ratio, not a dollar-value signal. Newly DISCOVERED deals arrive with `dids_score < 1` (raw/unscored). Look at `acquisition_cost`/`estimated_resale` for real margin, not just the score.
- Grading is routinely STALLED (last GRADED was Aug 10; `grading_results` silent since Jul 7 on local). New deals sit unscored until the DIDS worker (`grading_nodes`) is restarted.

## Revenue-scan column gotchas (verified Aug 13 2026 noon scan)
- `altair.content_ideas` has NO `discovered_at` column — it uses `created_at`. Columns: `id, title, description, angle, source_cycle, deal_data(jsonb), category(default hardware_deals), priority, submitted_by, created_at, status(default pending_review)`. These are affiliate-launch/MLM review ideas, NOT keyword-volume data.
- The actual "high-volume keywords" live in `public.keyword_inventory` (remote): `phrase, estimated_volume, opportunity_score, status(discovered/winning/ready_to_draft/analyzed/generated/no_volume), discovered_at`.
- ⚠️ `keyword_inventory.estimated_volume` is VARCHAR holding NON-NUMERIC values (`unknown`, `high`, etc.) — `estimated_volume::int` throws `invalid input syntax for type integer`. Do NOT cast; filter as text, or isolate numeric rows with `estimated_volume ~ '^[0-9]+$'` first.
- `marketplace_listings` has NO "Buy Score" column. Its score columns: `flip_score` (integer; mostly 0, with a suspicious default cluster at 52 = ~1190 rows), `deal_score` (text), `discount_pct` (numeric). "Buy Score > 200%" ALWAYS means `deal_pipeline.dids_score > 200`.

## Staleness detection (revenue-scan quick checks)
One query each to spot a stalled pipeline without a full scan:
- Grading: `SELECT status, max(updated_at) FROM public.deal_pipeline GROUP BY status;` — if `GRADED` max(updated_at) is >24h old while DISCOVERED keeps growing, `grading_nodes` is stalled.
- Crypto scout: `SELECT max(created_at), count(*) FROM public.crypto_intel_log;` — last write >1d = scout stalled (was 5d stalled on Aug 13).
- MLM: `SELECT company, count(*) FROM people.mlm_affiliations GROUP BY company;` — a tiny company set (only Sipology/21) means the mlm source is thin, not a failure.
- Listings: `SELECT count(*), max(created_at) FROM public.marketplace_listings;` — max(created_at) should track ~now() (runs every few min).

## Exact column schemas (verified Aug 21 2026 6am scan)

`deal_pipeline` (remote `ecosystem_central`) PK is **`deal_id` (uuid) — there is NO `id` column**. `SELECT id ...` throws `column "id" does not exist`. Full columns:
`deal_id uuid, source_platform varchar, external_listing_id varchar, title text, status (DISCOVERED/GRADED), tier varchar, dids_score numeric, acquisition_cost numeric, estimated_resale numeric, actual_resale numeric, fl_cogs numeric, metadata jsonb, created_at timestamptz, updated_at timestamptz`.

`crypto_intel_log` (remote) summary field is **`summary`, NOT `description`**. `intel_type` and `severity` are plain `text` (NOT a DB CHECK enum, despite the note above). Full columns:
`id bigint, source_url text, source_name text, project_name text, influencer_name text, intel_type text, severity text, summary text, raw_text text, entities jsonb, discovered_at timestamptz, processed boolean, knowledge_bridge_id int, created_at timestamptz`.

`people.mlm_affiliations` (remote `people_unified`): `id int, person_id int, company text, role text, date_joined date, date_left date, is_current boolean, rank text, source text, confidence smallint, notes text, created_at timestamp, updated_at timestamp`. "Current people" = `count(*) FILTER (WHERE is_current)`.

## GPU mispricing pitfall (A2000 / MI50 / V100 scan)

A2000 "6GB" listings at $29.99 / $0.99 with `QN20-*` in the title are **laptop/mobile MXM chips or $0.99 auction starts**, NOT desktop cards — do NOT flag as steals. `QN20-P3` / `QN20-P1` prefix = mobile variant. Desktop RTX A2000 12GB held $388–489 through Aug 2026. MI50 and V100 show up only as "Tesla blower fan adapter kit" noise (no actual cards) — filter those out. The "Steal"/"Dropped" `deal_tier` labels are unreliable (a $489 "Steal" can sit above the $388 market low).
