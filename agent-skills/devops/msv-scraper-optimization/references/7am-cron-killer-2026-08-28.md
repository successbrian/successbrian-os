# 7AM Cron Killer — Root Cause Analysis (Aug 28, 2026)

## The Discovery

**Pattern:** MSV enrichment throughput drops from ~700/hr at 6am to ~14/hr at 7am — exactly at 7:00:00 daily.

**Evidence:** Hourly completion timestamps show sharp cliff at 7am across multiple days.

## Root Cause

**Schedule registry entry ID 228:** `scout-health.log` — a **system-cron, heavy** job scheduled at `0 7 * * *` (every day at 7:00 AM).

```sql
-- From schedule_registry:
id=228 | name=scout-health.log | mechanism=system-cron | schedule_expr=0 7 * * * | compute=heavy | enabled=true
```

This is a root-level cron that runs system health checks, likely including:
- Process memory/CPU limits enforcement
- Service restarts for "unhealthy" processes
- Database vacuum/analyze
- Connection pool reclamation
- File handle cleanup

## Impact on MSV Scrapers

- **4 of 23 workers active** — workers 5-20 are essentially idle (~1,800 tasks each vs 9,500 for workers 1-4)
- **worker_id is NULL** on all completions — workers aren't claiming tasks properly
- **processing_time is NULL** — no instrumentation on scrape duration
- **Only 4 workers doing real work** at peak hours (2-6am): ~260/hr each = 1,040/hr combined
- **Daytime rate**: ~80-140/hr/worker (Cloudflare pressure + fewer workers)

## Fix Options

| Option | Action | Effort | Impact |
|--------|--------|--------|--------|
| **Move cron** | Change `0 7 * * *` to `0 5 * * *` or `0 9 * * *` | 5 min | Eliminates 7am crash entirely |
| **Exclude workers** | Add msv-scraper-* to health check exclusion list | 30 min | Keeps 7am check, protects workers |
| **Night-only mode** | Run enrichment 10pm-6am only | 10 min | Hits 80% of target, avoids 7am |
| **Add heartbeats** | Implement worker health reporting | 1 hour | Long-term visibility |

## Recommended Immediate Action

**Move `scout-health.log` from 7am to 5am** — before enrichment peaks at 2-6am. This is a 1-line crontab change.

```bash
# Find and edit the cron
crontab -l | grep scout-health
# Change 0 7 * * * to 0 5 * * *
crontab -e
```

## Location

The cron is likely in:
- System crontab: `/etc/crontab` or `/etc/cron.d/`
- Or managed via `schedule_registry` table with a root-cron mechanism

Check both. The `schedule_registry` entry with `mechanism=system-cron` suggests it's synced to system crontab.

## Verification

After fix, monitor hourly completions:
```sql
SELECT EXTRACT(HOUR FROM completed_at) as hour, COUNT(*) 
FROM people.tasks 
WHERE task_type = 'msv_enrich' AND status IN ('completed','done')
  AND completed_at >= CURRENT_DATE
GROUP BY hour ORDER BY hour;
```

Should show sustained 600-1000/hr through 7am+ instead of cliff.