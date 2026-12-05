# Multi-Database Pipeline Health Check Pattern

**Session:** Jul 19, 2026 — Fresno lead pipeline growth analysis across 3 data stores

## Problem

Lead pipelines span multiple databases. A "geo growth per hour" question requires joining data across:
- **leads_db** (PostgreSQL) — people_pool, leads_raw, unified_agents, enrichment_queue
- **ecosystem_central** (PostgreSQL) — lead_scraper.oliabo_leads, lead_scraper.oliabo_edina_leads, lead_scraper.opportunity_mine, pipeline.searxng_results, pipeline.searxng_query_queue, marketplace_listings
- **AnythingLLM** (SQLite at `/home/successbrian/anything-llm/server/storage/anythingllm.db`) — workspace_documents for real-estate workspace

No single DB has the full picture. The "Fresno growth per hour" question required checking all three.

## Pattern: Systematic Cross-DB Geo Analysis

### 1. Discover Schemas First

```sql
-- leads_db
\dt -- list tables
\d people_pool -- find location columns (location_city)

-- ecosystem_central
\dn -- list schemas (lead_scraper, pipeline)
\d lead_scraper.oliabo_leads -- location_city, tags, created_at
\d pipeline.searxng_results -- query, results JSONB, created_at
\d pipeline.searxng_query_queue -- query, agent_id, status, created_at

-- AnythingLLM (SQLite via Python)
SELECT name FROM sqlite_master WHERE type='table';
```

### 2. Search All Location Column Variants

Don't assume `city` — check `location_city`, `city`, `location`, `address`, `data->>'city'` (JSONB).

```sql
-- PostgreSQL: search across all tables with city-like columns
SELECT table_name, column_name FROM information_schema.columns
WHERE column_name ILIKE '%city%' OR column_name ILIKE '%location%'
AND table_schema NOT IN ('information_schema', 'pg_catalog');
```

### 3. Query Each Source with Time Windows

```sql
-- Total + last hour + last 24h + email coverage
SELECT
  COUNT(*) as total,
  MIN(created_at) as first,
  MAX(created_at) as last,
  COUNT(*) FILTER (WHERE created_at > NOW() - INTERVAL '1 hour') as last_hour,
  COUNT(*) FILTER (WHERE created_at > NOW() - INTERVAL '24 hours') as last_24h,
  COUNT(email) FILTER (WHERE email IS NOT NULL) as with_email
FROM table
WHERE location_city ILIKE '%fresno%';
```

### 4. SearXNG Pipeline — Query Rate as Leading Indicator

`pipeline.searxng_query_queue` shows scout ACTIVITY (queries fired), while `searxng_results` shows OUTPUT (results returned). Both grow when scouts are active; both flatline when scouts die.

```sql
-- Hourly query rate
SELECT date_trunc('hour', created_at) as hour, COUNT(*) as queries
FROM pipeline.searxng_query_queue
WHERE query ILIKE '%fresno%' AND status = 'completed'
GROUP BY 1 ORDER BY 1 DESC LIMIT 48;

-- Hourly result volume
SELECT date_trunc('hour', created_at) as hour, COUNT(*) as results
FROM pipeline.searxng_results
WHERE query ILIKE '%fresno%'
GROUP BY 1 ORDER BY 1 DESC LIMIT 48;
```

### 5. Oliabo Leads — Tagged Reservoir

`lead_scraper.oliabo_leads` has `tags` array. Tagged Fresno = scout-processed. Untagged = reservoir.

```sql
-- Tagged (processed by scouts)
SELECT COUNT(*) FROM lead_scraper.oliabo_leads
WHERE location_city ILIKE '%fresno%' AND tags @> ARRAY['fresno'];

-- Untagged (waiting for scout restart)
SELECT COUNT(*) FROM lead_scraper.oliabo_leads
WHERE location_city ILIKE '%fresno%' AND NOT (tags @> ARRAY['fresno']);
```

### 6. AnythingLLM — Document Corpus Check

```python
import sqlite3
conn = sqlite3.connect('/home/successbrian/anything-llm/server/storage/anythingllm.db')
# workspace_documents has workspace_id, title, text, created_at
# Join workspaces to find 'real-estate' workspace_id=3
```

## Jul 19 Fresno Findings (Reference)

| Source | Total Fresno | Last Hour | Last 24h | Status |
|--------|-------------|-----------|----------|--------|
| leads_raw (JSONB data->>'city') | 11,054 | 50-827/hr | Active | **ACTIVE** |
| searxng_query_queue | 3,108 | 17-342/hr | Active | **ACTIVE** |
| oliabo_leads (tagged) | 500 | 0 | 0 since Jul 13 | **STALLED** (scouts offline) |
| oliabo_leads (untagged reservoir) | 215,076 | — | — | **WAITING** |
| unified_agents (city col) | 4,006 | 0 | 0 since May 15 | **STALE** |
| marketplace_listings | 1 | 0 | 0 | Minimal |
| enrichment_queue | 0 | 0 | 0 | Empty |

**Key insight:** 215,076 untagged Fresno leads = massive reservoir. 3 scouts died Jul 14 (not systemd services, not in Lyra SERVICES). Fixed Jul 19: all 9 Oliabo gateways now systemd services + in Lyra SERVICES.

## Saturday Deep-Dive Checklist Addition

Add to Saturday 7am/8am jobs:

```
☐ Multi-database geo pipeline health (run for top 5 active geos)
  → leads_db.leads_raw (last 24h growth, email %)
  → ecosystem_central.pipeline.searxng_results (hourly result rate)
  → ecosystem_central.pipeline.searxng_query_queue (hourly query rate)
  → ecosystem_central.lead_scraper.oliabo_leads (tagged vs untagged)
  → leads_db.unified_agents (staleness check)
  → AnythingLLM real-estate workspace (doc freshness)
☐ Compare scout-active vs scout-offline geos
☐ Flag any geo with >0 reservoir but 0 hourly growth = scout issue
```