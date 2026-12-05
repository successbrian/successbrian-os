# Pipeline Health Check + A2A Escalation — Sep 7, 2026 18:54 CDT

## Context
Cron job ran a full pipeline health check across the SuccessBrianOS ecosystem, logging
results to `monitoring_system_health` and escalating critical issues to `meghan-alpha`
via A2A + `knowledge_bridge` fallback.

## DB Connection (cron context)
```bash
# Env vars already exported in cron environment:
PGHOST=100.118.53.47      # NOT "k11" — hostname does not resolve
PGUSER=successbrian
PGPASSWORD='Succe55Brian!2026'
PGDATABASE=ecosystem_central
PGPORT=5432
```
**Pitfall:** Trying `psql -h k11` fails with "could not translate host name to address".
The hosts file has `K11-ALPHA` aliased to `127.0.1.1`, but the DB is on a different IP
(`100.118.53.47`). Always use the env vars, not the hostname.

## Tables Queried (with correct column names)

### monitoring_system_health
```
Columns: id, system_name, check_name, status, value, threshold, message, checked_at
Stale threshold: >30 minutes from checked_at
```
**Finding:** ALL 43 existing entries last checked 2026-07-25 (43 days stale).
pipeline_watchdog_v2 daemon is dead.

### production_hourly
```
Columns: id, pipeline_name, hour_bucket, metric_name, metric_value, metric_unit,
         is_rate, goal_id, target_value, on_track, alert_triggered, alert_severity,
         notes, recorded_at
```
**Finding (Sep 7 01:00 bucket):**
- `vcs_enricher` → `vera_throughput` = 0.0 (CRITICAL), `vera_backlog` = 0.0
- `email_engagement` → `emails_sent_hour` = 0.0 (CRITICAL)
- `revenue` → `revenue_hour` = 0.0 (CRITICAL)
- `oliabo_leads` → `leads_with_email_hour` = 3488 (improved from 0 at Sep 6)

### pipeline_throughput
```
Columns: id, snapshot_at, pipeline_name, pending_count, in_progress_count,
         daily_target, hourly_actual_last1h, on_track, notes,
         completed_today, cf_blocks_today, failed_today
```
**Finding (18:30 snapshot):**
- msv_enrich: 705,290 pending, 2,054 completed today, 452 CF blocks, 732 failures
- msv_lookup: 2,024,111 pending, on_track=true, 0 completed (baseline)

### pipeline_health
```
Columns: check_time, period, total_new_names, sources_active, sources_error,
         alert_triggered, alert_reason
```
**Finding:** 3 low-name-discovery alerts in 24h:
- Sep7 17:56 — "Only 1 names this hour (target >=5)"
- Sep7 08:55 — "Only 2 names this hour (target >=5)"
- Sep7 02:06 — "Only 4 names this hour (target >=5)"
65 sources active, 1-3 sources_error per check.

### velocity_events
```
Columns: (assumed: id, event_type, created_at, ...)
```
**Finding:** Latest event 2026-07-19 00:17:29 — 50+ days stale. Should be <30 days.

## Process Checks (ps aux | grep)
- vera_enricher: PID 20913, running `--seed-limit 50 --batch 5 --max-queries 4 --sleep 300`
  Started Sep7 18:42. Process alive but 0 throughput (DeepSeek balance negative).
- thatsthem_scraper: PIDs 27632, 27634 (--id=1,2). Started Sep6.
- thatsthem_slow_scraper: PID 28375 (--immediate). Started Sep6.

## Escalation Flow (this session)
1. INSERT 10 rows into monitoring_system_health (system_name='altair_pipeline_health_check')
2. A2A message/send to meghan-alpha → Response: {"sent":true, "message_id":"...", "delivery":"queue"}
3. INSERT into knowledge_bridge (source_agent='altair', target_agent='meghan-alpha', urgency='critical') → id=7610
4. Verified both escalation paths landed.

## Reusable Script
`scripts/cron_a2a_escalate.py` — standalone cron-safe escalation with full fallback chain.
```bash
python3 /path/to/scripts/cron_a2a_escalate.py "meghan-alpha" "ALERT: ..." critical
```
