# Production Reaction Engine: MSV False Diagnosis Incident — Aug 31, 2026

## Incident Summary

**Date:** Aug 31, 2026 05:13 UTC
**Component:** Production Reaction Engine (production_reactions.py)
**False Claim:** "MSV pipeline is broken, not stalled — msv_queue last fed June 22, 2026 (70+ days ago) — 41 MSV worker processes running at 0.0–0.8% CPU (idle, no work) — wasting ~80GB RAM"

## Verified Reality

| Claim | Reality |
|-------|---------|
| "MSV pipeline broken since June 22" | **FALSE** — scrapers running, producing ~1,900 emails/day |
| "msv_queue last fed June 22" | **FALSE** — msv_queue is NOT the scraper pathway; scrapers write direct to people.people |
| "41 idle workers wasting 80GB RAM" | **FALSE** — ~15 active workers, all healthy |
| "people.people adds 87,140/day but never enqueued" | **PARTIAL** — people added, but enrichment (new_people/relatives) is 0 |

## Root Cause: Wrong Schema Queries

The reaction engine queried **non-existent/legacy tables**:

| Reaction Engine Query | Actual Table |
|----------------------|--------------|
| `lead_scraper.oliabo_leads` | `public.oliabo_leads` |
| `ecosystem_central.deal_pipeline` | `public.flip_deals` / `public.flip_sales` |
| `velocity_events` | `public.flip_sales.sold_at` |
| `pgrep msv_lookup` | Workers: `msv_scraper.py`, `msv_scraper_firefox.py`, `verified_msv_scraper.py` |
| `msv_queue` depth | Scrapers bypass queue, write direct to `people.people` |

## Correct Diagnostic Source

**Always verify MSV health via `altair.msv_spotchecks`:**

```sql
SELECT * FROM altair.msv_spotchecks ORDER BY check_time DESC LIMIT 1;
```

This table shows:
- Scraper health (8/8 healthy)
- Email production (~1,900/day)
- Enrichment status (new_people = 0, relatives = 0)

## The Actual Break

| Stage | Status |
|-------|--------|
| Scrape MSV → emails | ✅ Working |
| Emails → new_people | ❌ **Dead** |
| Emails → relatives | ❌ **Dead** |

**Scrapers work. Enrichment pipeline is dead.**

## Lesson for Reaction Engine

1. **Never trust pre-run diagnostics without verifying against ground-truth tables**
2. **MSV health = altair.msv_spotchecks + process inspection, NOT msv_queue**
3. **Reaction engine's "msv_lookup_throughput" metric is misleading** — no process named msv_lookup exists
4. **Low throughput ≠ dead workers** — check `altair.msv_spotchecks` first

## Action Items for Reaction Engine

- [ ] Add `altair.msv_spotchecks` as primary MSV health source
- [ ] Remove `msv_lookup` process check (doesn't exist)
- [ ] Add enrichment pipeline health check (new_people/relatives write rate)
- [ ] Document that msv_queue is NOT the primary MSV pathway
- [ ] Fix schema queries to use actual table names

## Related Reference

See `msv-scraper-optimization/references/msv-reality-correction-2026-08-31.md` for full detail.