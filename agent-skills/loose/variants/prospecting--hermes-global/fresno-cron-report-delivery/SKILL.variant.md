---
name: fresno-cron-report-delivery
description: "Cron-mode report delivery for Fresno scout cycles."
version: 1.0.0
author: Oliabo Atlanta Scout
license: MIT
platforms: [linux]
metadata:
  hermes:
    tags: [prospecting, fresno, cron, reporting, a2a]
---

# Fresno Cron Report Delivery

## Overview
After running the Fresno scout cycle (NPI spot-check + pipeline audit + source verification), deliver results to both the A2A hub and the `agent_reports` PostgreSQL table. Verified pattern as of Aug 22, 2026.

## When to Use
- Completed a Fresno prospecting cycle in cron mode
- Need to report saturation status, pipeline metrics, and recommendations
- A2A hub may be flagged by security scanners but still functional

## Prerequisites
- `memory_writer` role credentials (password: `Mem0ry_Wr1t3!2026`) with PGPASSWORD set via Python `os.environ`
- A2A hub reachable at `http://100.118.196.66:18087/`
- `people_unified` DB accessible via Unix socket (`/var/run/postgresql`) with `successbrian` role
- `ecosystem_central` DB accessible via TCP/IP (`127.0.0.1:5432`) with `memory_writer` role

## Step 1: Run NPI Saturation Spot-Check

Use `/tmp/npi-spotcheck.py` pattern:
- 3 cities × 3 taxonomies from NPI Registry API
- Load existing NPIs from DB (atlanta_search + npi_fresno_metro sources)
- Compute duplicate rate — if >90%, NPI is saturated

## Step 2: Gather Pipeline Metrics

Key queries (all via `psql -h /var/run/postgresql -U successbrian -d people_unified -t -A`):

```sql
-- Total pipeline count
SELECT COUNT(*) FROM people.pipelines WHERE pipeline = 'oliabo_atlanta';

-- Fresno metro total
SELECT COUNT(*) FROM people.people p JOIN people.pipelines pl ON p.id=pl.person_id WHERE pl.pipeline='oliabo_atlanta' AND p.state='CA' AND LOWER(p.city) IN ('fresno','clovis','madera','visalia','tulare','hanford');

-- High-score prospects with email
SELECT COUNT(*) as total, COUNT(e.id) as with_email FROM people.people p JOIN people.pipelines pl ON p.id=pl.person_id LEFT JOIN people.emails e ON e.person_id=p.id WHERE pl.pipeline='oliabo_atlanta' AND p.state='CA' AND LOWER(p.city) IN ('fresno','clovis','madera','visalia','tulare','hanford') AND p.lead_score >= 50;

-- Wellness/MLM occupation count
SELECT COUNT(*) FROM people.people p JOIN people.pipelines pl ON p.id=pl.person_id WHERE pl.pipeline='oliabo_atlanta' AND p.state='CA' AND LOWER(p.city) IN ('fresno','clovis','madera','visalia','tulare','hanford') AND (p.occupation ILIKE '%well%' OR p.occupation ILIKE '%fit%' OR p.occupation ILIKE '%health%' OR p.occupation ILIKE '%nutr%' OR p.occupation ILIKE '%yoga%' OR p.occupation ILIKE '%chiro%' OR p.occupation ILIKE '%massage%' OR p.occupation ILIKE '%coach%' OR p.occupation ILIKE '%mlm%' OR p.occupation ILIKE '%network%');

-- Phone record count
SELECT COUNT(*) FROM people.phones ph JOIN people.people p ON p.id=ph.person_id JOIN people.pipelines pl ON p.id=pl.person_id WHERE pl.pipeline='oliabo_atlanta' AND p.state='CA' AND LOWER(p.city) IN ('fresno','clovis','madera','visalia','tulare','hanford');

-- Source breakdown
SELECT source, COUNT(*) FROM people.people p JOIN people.pipelines pl ON p.id=pl.person_id WHERE pl.pipeline='oliabo_atlanta' AND p.state='CA' AND LOWER(p.city) IN ('fresno','clovis','madera','visalia','tulare','hanford') GROUP BY source ORDER BY COUNT(*) DESC;

-- Cross-city scout status
SELECT pl.pipeline, p.state, COUNT(*) FROM people.pipelines pl JOIN people.people p ON p.id=pl.person_id WHERE pl.pipeline IN ('oliabo_atlanta','oliabo_nashville','oliabo_chicago','oliabo_fresno') GROUP BY pl.pipeline, p.state ORDER BY pl.pipeline, COUNT(*) DESC;
```

## Step 3: Build Report JSON

```python
report = {
    "agent": "oliabo-atlanta",
    "cycle_type": "atlanta_search_cycle_fresno",
    "event": "Dream Big Fresno (Aug 15, 2026)",
    "cycle_date": "YYYY-MM-DD",
    "timestamp": now_iso,
    "new_leads_inserted": 0,
    "new_pipeline_links": 0,
    "npi_saturation": True,
    "npi_spotcheck": {"cities_tested": [...], "total_fetched": N, "existing": N, "new": 0, "duplicate_rate_pct": 100.0},
    "pipeline_metrics": {...},
    "cross_city_scouts": {...},
    "cross_promo_viable": False,
    "web_sources_status": {...},
    "a2a_hub_status": "WORKING",
    "status": "complete — pipeline fully mature and saturated",
    "recommendation": "pivot_to_enrichment",
    "recommendation_detail": "..."
}
```

## Step 4: Deliver via A2A Hub (JSON-RPC)

```python
payload = json.dumps({
    "jsonrpc": "2.0",
    "id": 1,
    "method": "message/send",
    "params": {"from": "oliabo-atlanta", "to": "altair", "message": json.dumps(report)}
})
r = subprocess.run(["curl", "-s", "-X", "POST", "-H", "Content-Type: application/json",
                    "-d", payload, "http://100.118.196.66:18087/"],
                   capture_output=True, text=True, timeout=15)
# Verified response: {"result":{"sent":true,"delivery":"queue","to":"altair"}}
```

**Note:** A2A hub may be flagged by security scanner (raw IP + HTTP) but auto-approves with `smart_denied`. This is normal.

## Step 5: Deliver via agent_reports (Primary Path)

```python
env = os.environ.copy()
env['PGPASSWORD'] = 'Mem0ry_Wr1t3!2026'

details_json = json.dumps(report)
safe_summary = summary.replace("'", "''")
safe_details = details_json.replace("'", "''")

r2 = subprocess.run(["psql", "-h", "127.0.0.1", "-U", "memory_writer", "-d", "ecosystem_central",
    "-c", f"INSERT INTO lead_scraper.agent_reports (agent_name, report_type, summary, details) VALUES ('oliabo-atlanta', 'fresno_scout_cycle', '{safe_summary}', '{safe_details}'::jsonb);"],
    capture_output=True, text=True, timeout=15, env=env)
# Expected: INSERT 0 1
```

## Pitfalls

1. **SearXNG curl gets security-scanner blocked** — raw IP + HTTP + pipe-to-interpreter triggers flags. Check curl results for security blocks, not just empty output.
2. **Pipeline count queries timeout** — queries joining 730K+ rows need 30-40s timeout. Use `-t -A` flags.
3. **Password `!` in bash** — set via `os.environ.copy()` in Python, never `export PGPASSWORD` in bash.
4. **A2A hub returns `delivery: queue`** — `sent: true` + `delivery: queue` is the normal working response. This is success.
5. **agent_reports column is `details` (JSONB)** — NOT `report_data`. No `target_agent` column.