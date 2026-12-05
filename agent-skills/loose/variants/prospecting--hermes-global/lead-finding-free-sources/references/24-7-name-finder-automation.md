# 24/7 Name Finder Automation (June 10, 2026)

## Cron Job
- Name: `oliabo-name-finder`
- Schedule: `*/15 * * * *` (every 15 minutes)
- Mode: `no_agent` (script-only, no LLM cost)
- Script: `~/.hermes/scripts/name-finder.py`

## What It Finds Each Cycle

### 1. Pipeline.leads (all cities)
Migrates Edina-area real person names not yet in master table. Idempotent via NOT EXISTS check.

### 2. Funeral Home Obituaries (Morris Nilsen)
Scrapes obituary pages for survivor names. Extracts from "survived by" / "preceded in death by" text blocks. Filters out non-person words (funeral, service, donations, flowers, etc.).

### 3. leads_db MN Names
Pulls from the 58 real MN leads (nutrition hot list) with phone numbers. Excludes the 36M synthetic `edina_hermes_scout` garbage.

### 4. SearXNG City/Phrase Cycling
Cycles through Edina metro cities and obituary-related search phrases. Low yield but catches anything new.

## Storage
All new names stored as:
- `status = 'pending_export'`
- `quality_score = 30` (names only, no email)
- `source` reflects origin ('pipeline_leads', 'obituary_survivor', 'leads_db_mn')
- `city` normalized to lowercase

## Projected Yield
- Pipeline.leads: drained ~1,776 names (initial), ~0/cycle ongoing (fully migrated)
- leads_db: 58 total real leads (drains fast)
- Obituaries: variable — depends on new deaths published
- Total: ~200-500 names/day steady state after initial drain

## Key Fixes Applied
1. NULL city handling: `COALESCE(NULLIF(LOWER(city), ''), 'minneapolis')`
2. SQL quoting: use `name.replace("'", "''")` — never `json.dumps()` for SQL values
3. Cross-database: connect to leads_db directly, not via ecosystem_central
4. Garbage filter: exclude `edina_hermes_scout` source (combinatorial junk)
