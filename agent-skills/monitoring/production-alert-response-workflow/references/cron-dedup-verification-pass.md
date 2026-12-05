# Cron Dedup Verification Pass

Protocol for running `production_tracker.py` as a cron job when the deliverable is verifying whether NEW critical alerts fired (no fix action required). Confirmed 2026-09-17 13:29 CDT.

## Execution

Run in background (foreground hangs after pre-run):
```bash
cd /home/successbrian/.hermes/scripts && PGPASSWORD=sombalance timeout 300 python3 production_tracker.py 2>&1
```

## Post-Run Dedup Check

Query production_alerts for rows with triggered_at after the latest existing entry. If 0 new rows, all alerts were deduplicated (already tracked).

## Decision Rule

- New (pipeline, metric) pairs not in existing unacknowledged rows → report them
- All pairs duplicate existing unacknowledged rows → [SILENT]
- Never re-list existing alerts; never emit "all systems nominal"

## Key Insight

production_tracker.py dedup gate checks production_alerts for (pipeline_name, metric_name) rows that are acknowledged=false AND resolved=false before inserting. When a pre-run already wrote unacknowledged rows for the same 5 pairs, the tracker correctly skipped insertion — standard hourly pass, not a bug.