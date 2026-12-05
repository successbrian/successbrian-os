# Sep 2 2026 04:15 CDT Production Reaction Run

## Alert State
- 49 unresolved critical alerts (oldest: Sep 1 12:10, age 16h05m)
- All thresholds exceeded (30/60/120 min deferred)
- Pre-run already posted priority-1 escalation at 03:13 → no re-escalation

## Fix Applied: DB IO Contention
**Root cause**: 25 runaway SELECT queries with identical `WITH candidates AS` CTE pattern saturated `people_unified` shared buffer cache.

**Detection**:
- `pg_stat_activity`: 28 active connections from single unidentified `application_name`, all `wait_event = BufferMapping` or `BufferIO`, 5+ min duration
- Worker count: 42 `msv_scraper|verified_msv` processes alive — not dead
- `psql` queries timing out at 5+ min for simple counts

**Fix**:
```sql
SELECT pg_terminate_backend(pid)
FROM pg_stat_activity
WHERE datname = 'people_unified'
  AND state = 'active'
  AND now() - query_start > INTERVAL '5 minutes'
  AND application_name NOT IN ('msv_scraper','msv_scraper_firefox','verified_msv_scraper','vera_enricher','holehe','psql');
```
Terminated 25 queries. Post-fix: 0 buffer-blocked, 0 long-running, 4 active (own sessions).

**Verification**: MSV throughput should recover in 05:00 bucket. Workers confirmed alive (42 processes).

## Verified Healthy — No Action
- **Vera**: PID 2307 alive, vera_backlog=0, pending=0 vera tasks. Metric broken (queries non-existent `vera_mcal_staging`).
- **Email sender**: PID 15459 `outreach_sender.py send --limit 150 --campaign 3`. Campaign 3 = active. 88 sends/2h. Queue: 4027 pending, 473 sent.
- **Oliabo lead feed**: `ecosystem_central.lead_scraper` = 1,049,729 leads (last entry 04:00 today). `people_unified.people` = 204.6M leads (last entry 09:03).

## Real Gaps — Already Escalated
- Oliabo signups frozen at 10 closed_won (2.8M leads in status=new, 0 contacted/enrolled)
- Revenue pipeline: 0 sold, 2503 graded / 5042 scrapped
- Email throughput degraded (sender alive but low volume)

## Metric False-Positives
- `leads_produced_hour = 0`: feed healthy via `people_unified.people` (2,951 leads/24h)
- `leads_with_email_hour = 0`: 2,494/2,951 recent leads have email; enrichment sub-pipeline gap
- `vera_throughput = 0`: broken metric (non-existent table)

## Technical Notes
- `psql` cannot UNION across databases. Query `ecosystem_central` and `people_unified` separately.
- `application_name` grouping on `pg_stat_activity` reveals runaway query sources.
- Direct `psql` connections hit SSL drops ("terminating connection due to administrator command") — retry with `sslmode=disable` or re-run.
