# MSV Pipeline Reality Check — August 31, 2026

## Executive Summary

**The MSV scrapers ARE running and producing emails. The enrichment pipeline (emails → new_people/relatives) is BROKEN.**

This contradicts the reaction engine's report claiming "MSV pipeline broken since June 22" and "41 idle workers wasting 80GB RAM."

---

## Verified Reality (Direct DB + Process Inspection)

### Scrapers: ✅ RUNNING
- **15 MSV processes active** (ps aux | grep msv)
- **8 scrapers healthy** per `altair.msv_spotchecks` (4 firefox + 4 chromium)
- **~1,900 emails/day, ~400/hour** produced consistently
- **Zero Cloudflare blocks** (per-record fingerprint randomization working)

### Enrichment Pipeline: ❌ BROKEN
| Metric | Value | Status |
|--------|-------|--------|
| `new_people` writes (day) | **0** | Broken |
| `new_people` writes (hour) | **0** | Broken |
| `relatives` writes (day) | **0** | Broken |
| `relatives` writes (hour) | **0** | Broken |

**The scrapers extract emails → emails sit in queue → never written to `people.people` as new_people or relatives.**

---

## Process Evidence (Aug 31, 05:20)

```
msv_scraper.py --id=17,18,20,5,6,8,11,12,14,15  → RUNNING (since Aug 30)
msv_scraper_firefox.py --id=2,3                → RUNNING
verified_msv_scraper.py --id=1,3,5,7,8          → RUNNING
Total: ~15 processes, all active, low CPU (0.0-0.6%)
```

**NOT 41 idle workers. NOT 80GB RAM wasted.**

---

## Spotcheck Data (altair.msv_spotchecks)

Latest checks (05:15 UTC, 05:00, 04:45, 04:30, 04:15, 04:00, 03:45, 03:30, 03:15, 03:00):

```json
{
  "overall": "degraded",
  "data_metrics": {
    "emails": {"day": 1933, "hour": 401, "alert_hours": 988},
    "relatives": {"day": 0, "hour": 0, "alert_hours": 0},
    "new_people": {"day": 0, "hour": 0, "alert_hours": 0}
  },
  "scraper_health": {
    "total": 8,
    "details": {"msv-firefox@1-4": true, "msv-scraper@1-4": true},
    "healthy": 8
  },
  "zero_write_metrics": ["new_people", "relatives"]
}
```

**Key: `zero_write_metrics` explicitly lists the broken stages.**

---

## Root Cause

**The feeder from MSV email extraction → people enrichment is missing/broken.**

Pipeline stages:
1. ✅ Scrape MSV → extract emails (WORKING)
2. ❌ Emails → enrich → write `new_people` / `relatives` (BROKEN)
3. ❌ `new_people` → MSV queue for re-verification (BROKEN)

The reaction engine diagnosed "MSV pipeline broken" by querying wrong tables/schemas (`lead_scraper.oliabo_leads` doesn't exist, `ecosystem_central.deal_pipeline` doesn't exist, `velocity_events` doesn't exist).

---

## What Needs Fixed

**Find and restore the pipeline step that takes MSV emails → enriches → writes to `people.people` (or wherever new_people goes).**

This is NOT a scraper issue. Scrapers are fine. The enrichment consumer is dead.

---

## Action Items

1. **Trace the email → new_people pipeline** — find where it stops
2. **Check `people.tasks` for enrichment tasks** — are they being created?
3. **Verify `people_enricher` service** — is it running?
4. **Do NOT kill MSV workers** — they're the only thing working
5. **Do NOT restart scrapers** — they're producing

---

## Related Files

- `references/msv-enrichment-operations.md` — main playbook
- `references/mavity_msv_poisoning_aug30_2026.md` — historical duplicate people issue (separate from this)
- `altair.msv_spotchecks` table — live monitoring source