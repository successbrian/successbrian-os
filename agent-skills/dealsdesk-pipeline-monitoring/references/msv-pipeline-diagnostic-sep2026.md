# MSV Pipeline Diagnostic — September 2026

## Incident Summary
- **Initial claim**: "MSV broken since June 22" — **CORRECTED**
- **Reality from `altair.msv_spotchecks`**: Scrapers ARE running and producing emails
- **Actual break**: Feeder from emails → `new_people`/`relatives` is dead (0 writes)

## Spotcheck Data (Last 24h)

| Metric | Value | Status |
|--------|-------|--------|
| Emails/day | ~550 | ✅ Producing |
| Emails/hour | 190-360 | ✅ Active |
| Scrapers healthy | 7-8/8 | ✅ Running |
| **New people written** | **0** | ❌ **Broken feeder** |
| **Relatives written** | **0** | ❌ **Broken feeder** |

## Process Confirmation

```
msv_scraper.py --id=17,18,20,5,6,8,11,12,14,15,25467  → RUNNING (Aug 30)
msv_scraper_firefox.py --id=2,3,11241,12678           → RUNNING
verified_msv_scraper.py --id=1,3,5,7,8                 → RUNNING
```

**~15 MSV processes active. Not 41 idle workers.**

## The Actual Break

| Stage | Status |
|-------|--------|
| **Scrape MSV → emails** | ✅ Working (~1,900/day) |
| **Emails → new_people** | ❌ **0 writes** |
| **Emails → relatives** | ❌ **0 writes** |

**The scrapers work. The email extraction works. The enrichment to `people.people` (or wherever new_people goes) is dead.**

## What Needs Fixed

**Find the pipeline step that takes MSV emails → enriches → writes to `people.people` (or wherever new_people goes). That step is silent.**

## Overnight Watch

| Trigger | Action |
|---------|--------|
| MSV scrapers drop < 6 | Alert → restart `msv_scraper.py` processes |
| MSV emails/hour < 50 | Alert → scraper stall |
| new_people still 0 by 06:00 | Trace email→people pipeline, report exact break point |

## Related Files

- `altair.msv_spotchecks` table — 15-min interval health checks
- `/home/people_enricher/scrapers/msv/` — scraper scripts
- `references/2026-09-02-deal-hunter-http429-recurrence.md` — related pipeline monitoring

## Key Learning

**Don't trust second-hand "system down" reports. Verify against source tables (`altair.msv_spotchecks`) and live processes (`ps aux`). The scrapers were running all along — the enrichment feeder was the silent failure.**