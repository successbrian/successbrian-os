---
name: ecosystem-pipeline-health
description: Pipeline health check workflow for ecosystem monitoring.
version: 1.2.0
author: Altair
license: MIT
tags: [pipeline, health-check, monitoring, cron, ecosystem]
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Ecosystem Pipeline Health Check

Class-level skill for running systematic pipeline health checks on the SuccessBrianOS ecosystem. Covers velocity aggregation, production hourly freshness, pipeline throughput stalls, pipeline health cron status, process supervision, and velocity events staleness.

## When to Use

- Scheduled cron health checks (velocity-daily-update, pipeline-health cron)
- After Mavity Watchdog alerts (service_down, pipeline_stall, kpi_critical, pipeline_zero_output)
- When revenue metrics show zero for extended periods
- Proactive: Brian's request for "pipeline status" or "health check"
- **TABLE MISSING crisis**: When monitoring tables don't exist in queried DB — complete the check anyway, log findings, escalate immediately

## Pre-Flight

**Check Brian's schedule first**: `bash /home/agents/workspace/scripts/check_brian_schedule.sh now`
**Check A2A inbox**: If `~/.a2a-alert` exists, read `~/A2A-INBOX.md` for Mavity Watchdog alerts (flags: service_down, pipeline_stall, backlog_warning, hit_rate_low, kpi_critical, pipeline_zero_output), then clear both files
**Mavity Watchdog**: A2A inbox alerts from Mavity are a PRIMARY trigger for comprehensive health checks — do not skip just because no explicit Brian request

## DB Connection

**Host**: `psql -h /var/run/postgresql -U successbrian -d ecosystem_central` (Unix socket, works in cron)
**Alt**: `PGPASSWORD=successbrian psql -h 127.0.0.1 -U postgres -d ecosystem_central` (TCP)
**DB**: `ecosystem_central`

**IMPORTANT**: monitoring_system_health, pipeline_health, production_hourly, pipeline_throughput, and velocity_events tables exist in the **altair** DB (not ecosystem_central). Always verify table location with `\dt` before querying.

**Pitfall**: Cron env often has `PGPORT=6432` (wrong PgBouncer) and `PGUSER=postgres` with no PGPASSWORD. Fix cron crontab: `PGPORT=5432 PGUSER=successbrian`.
**Pitfall**: Monitoring table column names are non-obvious. Always verify with `\d tablename` in psql BEFORE writing queries (Sep 17 confirmed: `last_check`→`checked_at`, `hour_end`→`hour_bucket`, `checked_at`→`snapshot_at`, `event_time`→`timestamp`). LLMs guess wrong ~80% of the time.

## The 6-Step Health Check

### Step 1: Velocity Aggregator
```bash
python3 /home/successbrian/velocity_aggregator.py --daily
```
Reports deals entered/qualified/flipped/profit per stream (affiliate, content, real_estate, training). All zeros = revenue pipeline dead.

Also query: `SELECT * FROM velocity_metrics WHERE week_start = (SELECT MAX(week_start) FROM velocity_metrics) ORDER BY stream;`

### Step 2: Monitoring System Health — Stale Entries (>30 min)
```sql
SELECT id, system_name, check_name, status, checked_at
FROM monitoring_system_health
ORDER BY checked_at DESC LIMIT 10;
```
Check `checked_at` against NOW(). Entries >30min old indicate monitoring stall. Log new entry with INSERT INTO monitoring_system_health.

**Pitfall**: Tables listed in this step may be MISSING from the DB. If so, note in the INSERT details and continue — the check itself is the escalation.

### Step 3: Production Hourly — Recent Data
```sql
SELECT pipeline_name, metric_name, metric_value, metric_unit,
       on_track, alert_triggered, alert_severity, hour_bucket
FROM production_hourly
WHERE hour_bucket = (SELECT MAX(hour_bucket) FROM production_hourly)
  AND alert_triggered = TRUE
ORDER BY recorded_at DESC;
```
Check hour_bucket age. CRITICAL alerts with zero values = pipeline stalled.

**If TABLE MISSING**: Note in monitoring_system_health details and skip. Production data may be in ecosystem_central or may not exist.

### Step 4: Pipeline Throughput — Stalls
```sql
SELECT snapshot_at, pipeline_name, pending_count, in_progress_count,
       daily_target, hourly_actual_last1h, on_track, completed_today, cf_blocks_today
FROM pipeline_throughput
WHERE snapshot_at > NOW() - INTERVAL '6 hours'
ORDER BY snapshot_at DESC;
```
Key stall indicators: pending_count growing, in_progress_count = 0, hourly_actual far below daily_target/24.

**If TABLE MISSING**: Note in monitoring_system_health details. Historical snapshots are embedded in monitoring_system_health entries.

### Step 5: Pipeline Health — Cron Job Errors
```sql
SELECT check_time, period, total_new_names, sources_active, sources_error, alert_triggered, alert_reason
FROM pipeline_health
ORDER BY check_time DESC LIMIT 10;
```
Last entry vs NOW(). Sources_error > 0 persistent = cron trigger/function broken. Timer may fire but produce no entries.

**If TABLE MISSING**: This is a TABLE MISSING crisis — escalate immediately (see `references/table-missing-crisis-pattern.md`).

### Step 6: Process Verification
```bash
ps -eo pid,etime,%cpu,comm,args | grep -E 'vera_enricher|thatsthem-scraper|thatsthem_slow|holehe' | grep -v grep
```
Check: Are processes running? Systemd-supervised? **Zombie detection**: 0% CPU + age > 1 day = zombie (not functional). Key zombie suspects: thatsthem_scraper PIDs running 5+ days at 0% CPU, orphaned holehe processes. Cross-check with `systemctl is-active <service>` — service ACTIVE but orphaned PID persists = stale process not reaped by systemd.

## Velocity Events Staleness
```sql
SELECT stream, event_type, COUNT(*), MAX(timestamp), MIN(timestamp)
FROM velocity_events
GROUP BY stream, event_type ORDER BY stream, event_type;
```
Warn if latest event >30 days old. Critical if >60 days. Check each stream individually.

**If TABLE DROPPED**: Check `information_schema.tables`. If velocity_events is missing, check `monitoring_system_health` for historical JSON snapshots with velocity_events key. Last known: 2026-07-19 (62+ days stale as of Sep 19). Escalate immediately.

## TABLE MISSING Crisis Pattern

When 4+ core monitoring tables are MISSING from the queried DB (confirmed Sep 18-19 2026):

1. **DO NOT abort** — the check itself is the escalation
2. **DO NOT create the tables** — they may be intentionally in ecosystem_central
3. **Verify table location** across DBs: `SELECT table_name FROM information_schema.tables WHERE table_schema='public'` in both altair and ecosystem_central
4. **Log comprehensively** to monitoring_system_health with details noting which tables are missing
5. **Escalate via knowledge_bridge** immediately — this is a systemic infrastructure failure

See `references/table-missing-crisis-pattern.md` for full details and detection queries.

## Escalation Pattern

If issues found, escalate in this order:

1. **Knowledge bridge** — INSERT into `knowledge_bridge` table (`target='meghan-alpha'`, `source='altair'`, urgency IN ('routine','important','critical')). Synchronous, reliable in cron contexts. **PRIMARY escalation in cron.** (Confirmed working Sep 17 18:42 CDT — INSERT 0 1 to altair.knowledge_bridge succeeded immediately. Confirmed again Sep 19 21:19 — entries 2028 and 2029 both succeeded.)
2. **Monitoring health** — INSERT into `monitoring_system_health` (log the check for audit trail)
3. **A2A to meghan-alpha** — try hub (`http://100.118.196.66:18087/` via urllib.request in cron contexts) as tertiary

**Pitfall**: A2A hub to raw IP (`100.118.196.66`) triggers security scan in cron sessions → may enter pending_approval. knowledge_bridge INSERT is the reliable primary path in cron. A2A works in interactive sessions. **A2A hub has 0 agents Sep 17-19+ — KB is now permanent primary path.**

## Cross-System Staleness Correlation — SYSTEMIC CRISIS PATTERN

**CONFIRMED SEP 16-19+ 2026 (3+ days persistent)**: When ALL THREE of these are stale simultaneously, this is a systemic infrastructure failure, not a one-off:

1. `velocity_events` stale (>30 days, especially >60 days) — TABLE DROPPED as of Sep 18
2. `monitoring_system_health` stale (>30min since last entry, especially >1 hour) — 37/42 stale as of Sep 19 21:19
3. `pipeline_health` cron stalled (>1 day since last entry) — STALLED 8+ DAYS since Sep 11

**Detection query** (run all three together):
```sql
SELECT stream, MAX(timestamp) as last_event FROM velocity_events GROUP BY stream;
SELECT COUNT(*) as stale_entries FROM monitoring_system_health WHERE checked_at < NOW() - INTERVAL '30min';
SELECT MAX(check_time) as last_cron FROM pipeline_health;
```

**If ALL THREE are stale/stalling → escalate via knowledge_bridge to meghan-alpha IMMEDIATELY — this is a systemic crisis requiring Brian's decision.**

**Root cause chain (Sep 17, confirmed through Sep 19)**: Vera Gemini API 403 (key revoked at GCP) → enrichment stalled (msv_enrich 0 in-progress) → velocity_events pipeline severed (62+ days stale, table dropped Sep 18) → revenue pipeline dead (17+ days zero) → pipeline_health cron abandoned (8+ days). Also confirmed: DeepSeek balance issues and Gemini API 403 are primary upstream blockers for enrichment.

## Common Issues

| Symptom | Cause | Fix |
|---------|-------|-----|
| velocity_aggregator auth error | PGPORT=6432, no PGPASSWORD | Fix cron env: PGPORT=5432 PGUSER=successbrian |
| Pipeline health cron stalled | Trigger/function broken | Check pipeline_health trigger; manual repair |
| Pipeline health cron stalled 8+ days | SYSTEMIC — tables dropping, escalation failing | Escalate via KB immediately — requires Brian decision |
| msv_enrich 0 in-progress | Workers died / not supervised | Restart workers; verify systemd service files |
| Velocity events stale/dropped | Downstream pipeline halt; table dropped Sep 18 | Check vera_enricher, thatsthem scrapers; KB escalation |
| Cross-system staleness (all 3 stale) | SYSTEMIC crisis: API key revoked, enrichment dead | Escalate via knowledge_bridge immediately — requires Brian decision |
| Monitoring tables missing | TABLE MISSING crisis — tables dropped from schema | Verify across DBs; log to monitoring_system_health; KB escalation |
| Processes zombie (0% CPU, days old) | Not systemd-supervised | Create service files; supervise via systemd |
| Column names wrong on first query | Monitoring tables have non-obvious names | Use `\d tablename` in psql BEFORE querying. Confirmed mappings: velocity_events→created_at, monitoring_system_health→checked_at, pipeline_throughput→snapshot_at, pipeline_health→check_time, production_hourly→hour_bucket. Defaulting to created_at fails on 4 of 5 tables. |

## Cross-Reference

- `a2a-escalation-patterns` — A2A escalation fallback chain (detailed); see `references/pipeline-health-check-20260919.md` for Sep 19 complete health check
- `production-tracking-system` — Individual metric definitions and alert thresholds
- `second-brain` — Knowledge workflow for verified findings
- `references/pipeline-health-queries-2026-09-16.md` — Verified SQL/bash queries for all 6 health check steps
- `references/zombie-detection-and-a2a-pattern.md` — Zombie process detection and Mavity Watchdog A2A inbox pattern
- `references/table-missing-crisis-pattern.md` — TABLE MISSING crisis: detection, DB verification, escalation protocol (Sep 19 2026)
