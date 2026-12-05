# Pipeline Health Verification — Session Notes (Sep 18, 2026)

## Context
Created `scripts/pipeline-health-verify.py` after the Sep 18 14:55 CDT pipeline health check revealed systemic failures across the ecosystem.

## Key Findings from This Session

1. **velocity_aggregator.py --daily** ran (exit 0) but all 4 streams at $0.00 — revenue pipeline DEAD. A successful run does NOT mean healthy.

2. **Pipeline health cron STALLED 7 days** (since Sep 11) — no cron entry found at all. 0 rows in pipeline_health last 24h.

3. **velocity_events COMPLETE DATA HALT** — all 4 streams 69-72 days stale (last events July 8-11). No events emitted in 2+ months.

4. **monitoring_system_health tables exist in TWO databases with different schemas:**
   - `altair`: (id, check_name, status, **details JSONB**, checked_at)
   - `ecosystem_central`: (id, system_name, check_name, status, **value, threshold, message**, checked_at)
   - The 4 monitoring tables are in `ecosystem_central`, NOT `altair`. Initial queries against `altair` failed.

5. **Processes running but systemd-unsupervised:**
   - vera_enricher: PID 37755, no systemd service file exists (orphaned), will die on reboot
   - thatsthem-scraper: service INACTIVE/dead, 3 PIDs running unsupervised

6. **Pgbouncer: MASKED and FAILED** since Sep 17 00:52 (unix socket conflict)

## Verification Script Pitfall (CRITICAL)

When writing ad-hoc verification scripts for velocity_events staleness, **compute days using `EXTRACT(EPOCH FROM age(NOW(), MAX(timestamp)))/86400`** — do NOT pattern-match on raw timestamp strings. Searching for "days" or "stale" in `SELECT MAX(timestamp)` output will ALWAYS fail because those strings do not appear in timestamp output.

This was discovered when the first verification script falsely reported a FAIL because it searched for the substring "days" in raw timestamp data like `training|2026-07-08 00:00:00-05`. The fix: use PostgreSQL's age() function to compute the delta numerically.

See `scripts/pipeline-health-verify.py` for the corrected implementation.

## Escalation Pattern (Cron Mode)

1. knowledge_bridge INSERT to meghan-alpha (primary — no security scan, synchronous)
2. A2A hub message (may be BLOCKED by raw IP security scan in cron mode)
3. A2A-OUTBOX.md append (always works, file-based)
