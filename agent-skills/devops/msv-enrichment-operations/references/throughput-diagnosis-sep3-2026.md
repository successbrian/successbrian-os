# MSV Enrichment Throughput Diagnosis — Sep 3, 2026

## Key Finding: The 9k vs 30k Gap is NOT a Service Failure

The main confusion this session: **MSV scrapers ARE producing data, but the throughput was misattributed to service failure.**

## Correct Metrics (NOT msv_enriched_at)

| Metric | Source Column | Last 24h | Notes |
|--------|--------------|----------|-------|
| MSV emails collected | `people.emails.source ILIKE '%msv%'` | ~34,500/day | Emails, not unique people |
| MSV people scraped | `people.people.msv_date` | ~12,000/day | Unique people records |
| MSV people fully enriched | `people.people.msv_result = 'found'` | ~10,700/day | ~88% success rate |

**Critical:** `msv_enriched_at` is NOT set by any scraper — it's NULL for 100% of records. Do not use it as a throughput metric.

## The 30k/day Target Misunderstanding

The user wants **30k unique PEOPLE per day**, not 30k emails. Actual performance:
- Sep 3: 12,176 people (37% of target)
- Aug 29: 39,717 people (132%) — anomaly spike only
- Sustained rate: ~9,500-12,000 people/day (32-40% of target)

## Diagnostic Pattern: Service Failure vs Queue Exhaustion

When a service appears "dead" but might have just finished its work:

```sql
-- 1. Check if vera_enricher has pending work (not just task queue)
SELECT COUNT(*) as pending
FROM people.tasks
WHERE task_type = 'vera_enrich'
  AND status = 'pending';

-- 2. Check if the person-level enrichment is progressing
SELECT 
    COUNT(*) as scraped_24h,
    COUNT(CASE WHEN msv_result = 'found' THEN 1 END) as found_24h,
    COUNT(CASE WHEN msv_result = 'verified' THEN 1 END) as verified_24h
FROM people.people
WHERE msv_date > NOW() - INTERVAL '24 hours';

-- 3. Check hourly throughput to see if scrapers are active
SELECT 
    date_trunc('hour', msv_date) as hour,
    COUNT(*) as people_count
FROM people.people
WHERE msv_date > NOW() - INTERVAL '24 hours'
GROUP BY hour
ORDER BY hour DESC;
```

If pending tasks = 0 and scraped_24h is increasing → service correctly exited (NOT dead)
If pending tasks > 0 and completed_24h = 0 → service genuinely stuck or crashed

## Service State Classification

| State | Indicators | Action |
|-------|-----------|--------|
| Healthy | Service active, pending work > 0, completions increasing | None |
| Idle (OK) | Service exited gracefully, pending work = 0, scrapers active | None — working as designed |
| Stuck | Service inactive, pending work > 0, completions = 0 | Restart |
| Degraded | Service active, pending work > 0, completions very slow | Investigate |

## Root Cause: Cloudflare Limiting Sustainable Throughput

The scrapers are working at full capacity — ~500-600 people/hour sustained. To hit 30k/day would require:
- **3x more scraper instances** (need ~50+ more workers)
- **More proxy IPs** for distributed scraping
- **Better Cloudflare bypass** techniques

Current fleet: 20 Chromium + 8 Verified + 4 Firefox = ~500-600 people/hour max sustainable throughput.