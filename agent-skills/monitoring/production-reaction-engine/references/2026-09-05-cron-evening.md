# Production Reaction Session — Sep 5 2026 18:32 CDT (evening update: 22:30 CDT)

## Trigger
`production_reactions.py --dry-run` found 4 unacknowledged, unresolved alerts (triggered 22:17:46).

## Pre-run Discrepancy
Pre-run cron script reported reactions to the 18:32 alerts — but the current 22:17 alerts are
a FRESH batch from the latest production_tracker run. Never trust pre-run scripts; always run `--dry-run`.
Cron log confirmed `production_reactions.py` timed out at 19:18–19:19 (30s limit) — pre-run output
may be from a partial execution that sent signals but didn't complete DB commits.

## Alerts & Actions

| Pipeline | Metric | Current/Target | Fix | Fix Result | Escalate? |
|---|---|---|---|---|---|
| msv_pipeline | msv_enrich_throughput | 7/400 | restart_msv_lookup (HUP to 26 scrapers) | Already applied by pre-run — throughput REGRESSED 24→7 | No (fix recently applied, 60-min window) |
| revenue | revenue_hour | 0/6.85 | check_revenue_pipeline (diagnostic) | False — no sold deals | No (6h cooldown active, last 22:15:05) |
| vera_enricher | vera_throughput | 0/100 | **SKIPPED** (DeepSeek hard-stop) | — | No (6h cooldown active, last 18:15:27) |
| email_engagement | email_engagement_hour | 0/5 | check_email_pipeline (diagnostic) | False — 0 enriched records | No (6h cooldown active, last 18:15:27) |

## HUP Restart Destructiveness — CRITICAL PITFALL (Sep 5 22:30 CDT)

The pre-run script sent `kill -HUP` to 26 msv_scraper PIDs (859, 3882, 4256, 19642, 21184, ...).
**ALL 26 PIDs are now DEAD.** The process supervisor started 36 replacement processes
(new PIDs: 5042, 5228, 5360, 51615, 54538, 54886, ...). But MSV throughput *regressed*
from 24/hr → 7/hr after the restart.

**Root cause**: `restart_msv_lookup()` uses `pgrep -f "msv_scraper.py"` which finds whatever
scrapers are currently running. If the HUP was recently applied (processes restarted by
supervisor with new PIDs), re-running the HUP kills the NEW processes — creating a
destructive cycle of restart churn with no throughput improvement.

**Verification pattern**:
```bash
# Before re-applying HUP, check elapsed times of current processes
ps -eo pid,etimes,cmd | grep msv_scraper | grep -v grep | awk '{print $1, $2, $3}' | sort -k2 -n
# If any process has etime < 60 min, HUP was recently applied — DO NOT re-apply
# If throughput is still low after HUP, the root cause is upstream (DeepSeek auth failure,
# CF rate limiting, data source dry) — NOT stale processes.
```

Same pattern for Vera: pre-run HUP'd PID 3685 (now dead), supervisor started PID 18526
(~17.5 min elapsed). Throughput still 0.0 — DeepSeek HTTP 401 auth failure is the root cause,
not a stuck process. Re-HUP-ing PID 18526 would kill the fresh worker for nothing.

## DB Contention from Process Churn (Sep 5 22:30 CDT)

With 36 MSV scraper processes running concurrent enrichment queries on the 209M-row
`people.people` table, even a simple `SELECT count(*) FROM people.tasks` query timed out
at 30s and 60s (succeeded at 120s). This is a secondary symptom of the MSV process churn.

## Decision: [SILENT] (22:30 CDT)

- Dry-run confirmed 4 active alerts (IDs 1480–1483)
- Live DB verified all 4 metrics still breached (MSV: 7, Vera: 0, Email: 0, Revenue: 0)
- All fixes already applied by pre-run script (HUP to MSV + Vera processes, diagnostics run)
- Escalations within 6h cooldown:
  - revenue.revenue_hour: 22:15:05 (15 min ago) ✅ cooldown active
  - vera_enricher.vera_throughput: 18:15:27 (4h 15m ago) ✅ cooldown active
  - email_engagement.email_engagement_hour: 18:15:27 (4h 15m ago) ✅ cooldown active
  - msv_pipeline.msv_enrich_throughput: no escalation in 6h, but fix just applied (HUP 26 PIDs),
    60-min escalation window not yet elapsed
- No new alerts generated (max alert ID = 1483, no IDs > 1483)
- **No NEW fixable problem**: fixes already applied, cooldown blocks escalation, no new alerts
