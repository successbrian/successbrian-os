---
name: intelligence-scouting
description: Build 24/7 intel DBs with scrapers, PG tables, and cron.
version: 1.0.0
author: Altair
tags: [intelligence, scouting, scraper, cron, postgresql, knowledge-bridge]
category: devops
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Intelligence Scouting System

Build a complete 24/7 intelligence database for any domain. Proven pattern — used for crypto ponzi tracking (21 projects, 20 influencers), MLM company intel (928 companies, 289 distributors), coin promoter intel (65 entries across KAS/ADA/SOL/BNB) on Aug 8, 2026, and SBOS Daily Markets+AI Brief on Sep 2, 2026.

## Class Variants

| Variant | Purpose | Output | Cadence |
|---|---|---|---|
| Threat / fraud scout | ponzi, collapse, exit_scam intel | `{domain}_projects`, `{domain}_influencers`, `{domain}_intel_log` | Hourly |
| Market data brief | prices, trending, macro flavor, AI signals | `market_intelligence`, `market_intel_signals`, markdown brief | Daily |
| Portfolio evaluator | allocation drift, concentration penalty, paper/live split | `portfolio_holdings`, `portfolio_allocations`, `portfolio_diversity_penalty` | Daily |
| Lead / people scout | contact harvesting, dedup, enrichment handoff | `people.people`, `people.emails`, `people_unified` | Every 15m |
| AI agency scout | companies needing AI services, target-fit scoring, people discovery | `ecosystem_central.companies`, `ecosystem_central.people`, `ai-agency` AnythingLLM workspace | Every 4h discovery + 4h enrichment |
| **Travel / Event intel** | conference announcements, hotel deals, flight deals, vendor intel, 2027 CES tracking | `intel_items`, `intel_log` (via public schema) | **2-3x/week** (Mon/Fri 19:00) |

## Architecture

Every intelligence system follows the same 4-layer architecture:

```
┌──────────────────────────────┐
│   Python Scraper/Brief (cron) │  ← multi-source, dedup, polite delays
├──────────────────────────────┤
│   PostgreSQL Tables           │  ← projects, influencers, intel_log, scout_runs OR market_intelligence
├──────────────────────────────┤
│   Hermes Cron (24/7)          │  ← --no-agent for scrapers, agent-driven for analysis
├──────────────────────────────┤
│   Knowledge Bridge + people   │  ← CRITICAL alerts, people_unified sync, Brian brief
└──────────────────────────────┘
```

## Database Tables

Four standard tables per intelligence domain:

```sql
CREATE TABLE altair.{domain}_projects (
    id SERIAL PRIMARY KEY, name TEXT UNIQUE NOT NULL, status TEXT,
    founders TEXT[], website TEXT, founded_date DATE, collapsed_date DATE,
    source_urls JSONB DEFAULT '{}', metadata JSONB DEFAULT '{}',
    created_at TIMESTAMPTZ DEFAULT NOW(), updated_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE altair.{domain}_influencers (
    id SERIAL PRIMARY KEY, name TEXT NOT NULL, aliases TEXT[], bio TEXT,
    follower_counts JSONB DEFAULT '{}', social_links JSONB DEFAULT '{}',
    telegram_links TEXT[], whatsapp_links TEXT[], medium_url TEXT,
    associated_projects TEXT[], threat_level TEXT,
    created_at TIMESTAMPTZ DEFAULT NOW(), updated_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE altair.{domain}_intel_log (
    id SERIAL PRIMARY KEY, source_url TEXT NOT NULL,
    project_name TEXT, influencer_name TEXT, intel_type TEXT,
    summary TEXT, raw_text TEXT, discovered_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE altair.{domain}_scout_runs (
    id SERIAL PRIMARY KEY, scout_type TEXT, sources_checked TEXT[],
    new_discoveries INT DEFAULT 0, runtime_seconds NUMERIC,
    created_at TIMESTAMPTZ DEFAULT NOW()
);
```

CRITICAL: Every intel_log entry MUST have a source_url. No source = doesn't exist.

## Python Scraper Pattern

Key rules:
- Deduplicate with `ON CONFLICT (name) DO UPDATE`
- 1.5s delay between pages — be polite
- 404 = log and move on, don't block the run
- Use LIMIT on large tables, never full scans

## Cron — Two Tiers

Tier 1 (scraper, --no-agent): `0 * * * * python3 {domain}_scout.py`
Tier 2 (analysis, agent-driven): runs after scraper, pushes CRITICAL to knowledge_bridge

HEARTBEAT.md: SQL queries for new discoveries, alert thresholds, silence rules, knowledge bridge push.

## Cron Scheduling Best Practice — **Always Audit Load First**

**NEVER** schedule a new cron at a fixed time (e.g., "8am daily") without checking the ecosystem load. Use the schedule orchestrator:

```bash
python3 /home/agents/workspace/scripts/schedule_orchestrator.py audit
```

This reveals jam slots (e.g., 08:00 = 47-48 jobs, 18 heavy) and low-load slots (e.g., 19:00 = 20 total, 4 heavy). Schedule new jobs in low-load windows to avoid resource contention.

**Sep 7, 2026 lesson**: Travel intel cron initially set for Tue/Thu 08:00 hit a major jam (47 jobs, 18 heavy). Moved to Mon/Fri 19:00 (20 total, 4 heavy) — clean slot across all weekdays.

**Rule**: For any new cron job:
1. Run `schedule_orchestrator.py audit`
2. Pick a slot with total < 25 AND heavy < 5
3. Avoid 00:00, 04:00, 06:00, 08:00, 12:00 — chronic jam hours
4. Prefer 19:00-23:00 or 11:00-13:00 windows

## Knowledge Bridge

CRITICAL findings → knowledge_bridge. Any `critical` message >4h old MUST trigger a huddle. Poll every 30 min.

## people_unified Sync

Influencers sync to people_unified. Separate cron at :05 after the hour.

## Real Examples

- Aug 8, 2026 — Crypto: 21 projects, 20 influencers, hourly cron, `/home/successbrian/scripts/crypto_intel_scout.py`
- Aug 8, 2026 — MLM: 928 companies, 289 distributors, daily cron, `/home/successbrian/scripts/mlm_intel_scout.py`
- Aug 8, 2026 — Coin promoters: 65 entries (KAS/ADA/SOL/BNB), daily cron, `/home/successbrian/scripts/coin_promoter_scout.py`
- Sep 2, 2026 — Markets+AI brief: CoinGecko prices + trending + Reddit trader chatter + intel_inbox AI signals, daily 8am CDT, `/home/successbrian/scripts/sbos_daily_markets_ai_brief.py`, `/home/successbrian/scripts/sbos_portfolio_evaluator.py`
- Sep 5, 2026 — DeFi Intel Pipeline: 68 sources (RSS, GitHub, Discord, forums, newsletters), 70+ entities, 8-table schema, hourly scraper + daily eval + Saturday brief, `/home/dealsdesk/scripts/intel_scraper.py`, `/home/dealsdesk/scripts/intel_daily_eval.py`

## Pitfalls

- Source blocking: Document and move on. Don't let one failure block the run.
- PG timeouts on large tables: Use LIMIT and indexed WHERE clauses.
- Test data: Purge TEST-/MOCK-/DEV-/SYNTH- prefixes immediately.
- Don't build scrapers when existing data sits unused. Grade the backlog first.
- Market brief schema mismatch: `market_intelligence` uses `topic`, `discovered_sku`, `raw_claim`, `confidence_score`, `source_url`, `status` — not generic `source_name/title/body`. `knowledge_bridge` uses `source_agent/target_agent/message` — not `sender/target/subject/body`. Always inspect table DDL before inserting.
- CoinGecko trending = social_signal noise: most rows are memecoins with no actionable edge. Filter by known universe or asset thesis before surfacing to Brian.
- Reddit flavor source: `r/.../hot.json` often 404s or rate-limits. Treat empty output as normal; never fail the brief because Reddit is down.
- Broker execution is a separate domain: info-layer brief + portfolio evaluator are paper-safe. Live execution requires explicit broker/platform choice from Brian and creds in env; do not invent execution paths.
- **Script output label vs actual marker types (Sep 6, 21:32 UTC):** `sb_financial_market_markers.py` prints "Global/macro/dominance markers: 14" from `ingest_global()`, but this combines TWO distinct `marker_type` values: 4 `macro` (global totals + 24h changes) + 10 `technical` (per-coin market cap dominance %). A DB query filtering `marker_type='macro'` returns **4 rows, not 14**. The remaining 10 are `marker_type='technical'`. Total per run: 24 price + 4 macro + 10 technical + 1 sentiment = 39 across 2 sources (CoinGecko + alternative.me).
- **Ingestion-report timing gap:** `sb_unified_financial_report.py` runs at ~13:53 UTC while market marker ingestion (`sb_financial_market_markers.py`) runs at ~21:32 UTC. The report always uses data from the PREVIOUS ingestion cycle — a ~7.5h data lag. Either move ingestion BEFORE the report, or add a post-ingestion report trigger so the daily brief reflects the latest markers.

## Files in This Skill

| File | Purpose |
|------|---------|
| scripts/intel_scraper.py | Hourly RSS/GitHub/Forum scraper |
| scripts/intel_daily_eval.py | Daily evaluation + Saturday brief generator |
| references/schema.sql | Complete CREATE TABLE statements |
| references/entity_keywords.json | Entity extraction keywords |
| references/high_value_terms.json | Priority scoring terms |
| references/source_configs.json | 68 source configurations |
| references/saturday_brief_logic.md | Categorization logic details |
| references/travel-event-intel-2026-09-07.md | Travel/Event intel setup & cron audit |

When the user asks you to "train" or prepare an existing Hermes agent for a research domain, do NOT assume a blank slate. Follow this audit-first pattern:

### Step 1 — Profile audit
Inspect `~/.hermes/profiles/<agent_name>/` for:
- `config.yaml` — existing model/provider/fallback chain
- `skills/` — whether skills exist
- `cron/`, `state/` — existing scheduled work
- `SOUL.md`, `MEMORY.md` — whether the agent has identity/context

### Step 2 — Asset reconciliation
Check whether seed data, schemas, or scripts already exist under `~/scripts/` or `/home/agents/workspace/` for the target domain. Common patterns:
- `{domain}_intel_seed.py` — one-time seed data for DB tables
- `{domain}_scout*.py` — existing scraper scripts
- `{domain}_prospects.json` — prospect/influencer seed data

Map these to the agent's expected data paths before creating anything new.

### Step 3 — Naming decision
If the user may rename the profile for generic reuse:
- Recommend a class-level name now (`crypto-scout`, `fraud-scout`, `market-scout`) rather than a platform-specific name (`onetrade`).
- Renaming a profile is a copy+edit operation; do NOT rename mid-task unless the user explicitly asks.

### Step 4 — Research queue setup
For multi-priority research targets, define the agent's queue explicitly:
- **Primary** — the domain it was originally built for (e.g., OneTrade exit-scam tracking)
- **Secondary** — new targets added by the user (e.g., OxusTech, "neo bank")
- Each target needs: data sources, alert thresholds, escalation path, and AnythingLLM workspace if one exists.

### Step 5 — AnythingLLM workspace
Check whether a dedicated workspace exists via `GET /api/v1/workspaces` with the working key. If not, either:
- Reuse an existing relevant workspace, or
- Create a new workspace named for the research domain.

## Crypto Research Agent Configuration

When configuring a crypto/fraud research agent specifically:

### Seed data mapping
If `{domain}_intel_seed.py` exists with projects/influencers:
- Verify it targets the correct Postgres DB (`ecosystem_central` vs `leads_db`).
- Verify table names match the agent's assigned schema, usually `altair.crypto_projects` and `altair.crypto_influencers` or a domain-specific variant.
- Seed data is idempotent by design — safe to re-run.

### Research priorities
Crypto research agents typically track:
1. **Ponzi / fraud projects** — status changes, collapse signals, reboot patterns, regulatory actions
2. **Key influencers / promoters** — activity status, new affiliations, location changes
3. **Reboot patterns** — same operators, new domain registration dates, stall tactics
4. **New entrants** — Telegram groups, behindmlm reviews, zachxbt movements

### Workspace naming
If no dedicated workspace exists:
- Prefer a generic name like `crypto-research` over a project-specific name like `onetrade`.
- This lets the workspace serve multiple targets without creating one per project.

## Pitfalls

- Source blocking: Document and move on. Don't let one failure block the run.
- PG timeouts on large tables: Use LIMIT and indexed WHERE clauses.
- Test data: Purge TEST-/MOCK-/DEV-/SYNTH- prefixes immediately.
- Don't build scrapers when existing data sits unused. Grade the backlog first.
- Market brief schema mismatch: `market_intelligence` uses `topic`, `discovered_sku`, `raw_claim`, `confidence_score`, `source_url`, `status` — not generic `source_name/title/body`. `knowledge_bridge` uses `source_agent/target_agent/message` — not `sender/target/subject/body`. Always inspect table DDL before inserting.
- CoinGecko trending = social_signal noise: most rows are memecoins with no actionable edge. Filter by known universe or asset thesis before surfacing to Brian.
- Reddit flavor source: `r/.../hot.json` often 404s or rate-limits. Treat empty output as normal; never fail the brief because Reddit is down.
- Broker execution is a separate domain: info-layer brief + portfolio evaluator are paper-safe. Live execution requires explicit broker/platform choice from Brian and creds in env; do not invent execution paths.
- **Script output label vs actual marker types (Sep 6, 21:32 UTC):** `sb_financial_market_markers.py` prints "Global/macro/dominance markers: 14" from `ingest_global()`, but this combines TWO distinct `marker_type` values: 4 `macro` (global totals + 24h changes) + 10 `technical` (per-coin market cap dominance %). A DB query filtering `marker_type='macro'` returns **4 rows, not 14**. The remaining 10 are `marker_type='technical'`. Total per run: 24 price + 4 macro + 10 technical + 1 sentiment = 39 across 2 sources (CoinGecko + alternative.me).
- **Ingestion-report timing gap:** `sb_unified_financial_report.py` runs at ~13:53 UTC while market marker ingestion (`sb_financial_market_markers.py`) runs at ~21:32 UTC. The report always uses data from the PREVIOUS ingestion cycle — a ~7.5h data lag. Either move ingestion BEFORE the report, or add a post-ingestion report trigger so the daily brief reflects the latest markers.
