# Sep 17 15:46 CDT — Pre-run Script Suggested Destructive MSV HUPs

## Context
Production reactions cron session. Pre-run script output showed `restart_msv_lookup()` suggesting SIGHUP to 10 MSV scraper PIDs (426, 1032, 1716, 62363, 62880, 63250, 63559, 63963, 64575, 65072).

## Key Finding
All MSV scraper processes (msv_scraper_v3.py and msv_scraper_firefox.py) started at **15:45 CDT** — approximately 1 minute before the pre-run data was collected. At the time of the pre-run, all PIDs had `etime < 60 min`.

If the pre-run's suggested HUPs had been executed, it would have caused **destructive restart-churn**: killing freshly-started processes that were still stabilizing, likely causing throughput regression (consistent with the observed pattern: 24→7/hr after re-HUP on Sep 5, 82→25/hr after re-HUP on Sep 5 23:50).

## Verification Performed
- `ps aux | grep msv_scraper` — confirmed 10+ processes all started 15:45-15:57 CDT
- `ps -o pid,etime -p <pid>` — all PIDs had etime 05:27 or less (< 60 min)
- `systemctl is-active vera_enricher.service` — FAILED (systemd inactive)
- DeepSeek status — DEPROVISIONED (KEY_NOT_FOUND in both altair and real-estate-lead .env)
- `production_reactions.py --dry-run` — "No active alerts to react to"
- `production_alerts` — 0 rows with `acknowledged=false AND resolved=false`
- `production_hourly` latest bucket (15:00 CDT) — 6 metrics with `alert_triggered=true`, all below target

## Correct Action Taken
[SILENT] — no fixes executed, no escalations.

## Lesson
Pre-run scripts can suggest destructive MSV HUPs on recently-started processes. Always verify MSV process elapsed times (`ps -o pid,etime -p`) before acting on any MSV restart suggestion, even from pre-run output showing low throughput. Low throughput + recent process start = upstream problem, not stale processes. Also: `pgrep -f "msv_scraper"` (without `.py`) catches both `msv_scraper_v3.py` and `msv_scraper_firefox.py` variants; `pgrep -f "msv_scraper.py"` (with `.py`) misses the firefox variant.