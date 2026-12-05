# MSV Pipeline Reality Correction — Aug 31, 2026

## The False Report

**Production Reaction Engine (Aug 31, 05:13 UTC)** claimed:
- "MSV pipeline is broken, not stalled"
- "msv_queue last fed June 22, 2026 (70+ days ago)"
- "41 MSV worker processes running at 0.0–0.8% CPU (idle, no work) — wasting ~80GB RAM"
- "people.people adds 87,140 new people/day but they are NEVER enqueued for MSV lookup"

**ALL FALSE.**

## Verified Reality (Aug 31, 2026 — via `altair.msv_spotchecks` + `ps aux`)

| Metric | Value | Status |
|--------|-------|--------|
| **Scrapers (8 total)** | 4 firefox + 4 chromium | ✅ All healthy |
| **Emails produced** | ~1,900/day, ~400/hour | ✅ Producing |
| **New people written** | **0/day, 0/hour** | ❌ **Broken** |
| **Relatives written** | **0/day, 0/hour** | ❌ **Broken** |
| **MSV processes** | ~15 active (not 41 idle) | ✅ Running |

## The Actual Break

| Stage | Status |
|-------|--------|
| **Scrape MSV → emails** | ✅ Working (~1,900/day) |
| **Emails → new_people** | ❌ **0 writes** |
| **Emails → relatives** | ❌ **0 writes** |

**The scrapers work. The email extraction works. The enrichment to `new_people`/`relatives` is dead.**

## Why the Reaction Script Got It Wrong

| Wrong Query | Correct Source |
|-------------|----------------|
| `lead_scraper.oliabo_leads` (doesn't exist) | `public.oliabo_leads` |
| `ecosystem_central.deal_pipeline` (doesn't exist) | `public.flip_deals` / `public.flip_sales` |
| `velocity_events` (doesn't exist) | `public.flip_sales.sold_at` |
| `pgrep msv_lookup` (no such process) | Workers are `msv_scraper.py`, `msv_scraper_firefox.py`, `verified_msv_scraper.py` |
| `msv_queue` last fed June 22 | `msv_queue` is NOT the MSV scraper pathway — scrapers write direct to `people.people` |

## Correct Diagnostic Protocol

**Before declaring MSV broken, ALWAYS check:**

```sql
-- Real-time scraper health
SELECT * FROM altair.msv_spotchecks ORDER BY check_time DESC LIMIT 1;

-- Process verification
ps aux | grep -E 'msv_scraper|msv_scraper_firefox|verified_msv' | grep -v grep

-- Email production (not queue depth)
SELECT COUNT(*) FROM people.emails WHERE created_at > NOW() - INTERVAL '24 hours' AND source ILIKE '%msv%';
```

## Root Causes (Actual)

1. **MSV feeder missing/broken** — `people.people` writes work, but email → enrichment pipeline dead
2. **Oliabo scrapers offline** — no heartbeat since Aug 22 (likely DeepSeek balance)
3. **DealsDesk graders/pipeline offline** — no flip_deals since Aug 6

## Lesson

**Never trust reaction engine diagnoses without verifying against `altair.msv_spotchecks` and live process inspection.** The reaction engine queries wrong/legacy schemas and produces misleading "broken since June 22" narratives.

The MSV **scrapers** are healthy. The **enrichment pipeline** (emails → new_people) is dead. Different fixes entirely.