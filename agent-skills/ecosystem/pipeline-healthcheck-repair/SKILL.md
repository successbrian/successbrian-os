---
name: pipeline-healthcheck-repair
title: Pipeline Healthcheck Stall Diagnosis and Repair
description: Diagnose and repair stalled pipeline cron jobs.
version: 1.1.0
author: Altair
license: MIT
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Pipeline Healthcheck Stall Diagnosis and Repair

## When to Use

Use when pipeline_health table entries are stale (>6 hours) or monitoring reports "PIPELINE HEALTH CRON: STALLED N days."

Also use when:
- velocity_aggregator.py --daily returns all streams at zero (revenue pipeline dead)
- monitoring_system_health entries are >30min stale (cron gap)
- 4 monitoring tables (production_hourly, pipeline_throughput, pipeline_health, velocity_events) are missing from public schema — **or the pipeline_health table itself does not exist** (causes meta-stall; see `references/monitoring-meta-stall.md`)
- vera_enricher / thatsthem-scraper processes running without systemd supervision
- A worker/service shows `active (running)` but writes ZERO data (silent stall — e.g. scraper hit rate collapsed, 0 person/enrichment writes per day). See `references/msv-scraper-debug-2026-09-30.md`
- Pipeline health escalation needed via knowledge_bridge to meghan-alpha

## Diagnosis Flow

### ⚠️ Cron-Mode Execution: execute_code Is Blocked — Use terminal Directly

When this health check runs as a scheduled cron job (no user present), `execute_code` is blocked by the approval gate with this exact error:

```
BLOCKED: execute_code runs arbitrary local Python (including subprocess calls that bypass shell-string approval checks). Cron jobs run without a user present to approve it. Use normal tools instead, or set approvals.cron_mode: approve only if this cron profile is intentionally trusted.
```

This is a **policy constraint, not a tool failure**. Do NOT retry `execute_code` — it will fail the same way every time. The gate blocks the subprocess call itself, not just the approval prompt. **Use `terminal` directly for every operation:**

- `python3 /home/successbrian/velocity_aggregator.py --daily`
- `psql` queries — one per terminal call, batched in parallel across multiple terminal calls
- `ps aux` / `systemctl` process and service checks
- `rm` to clear A2A alert files after reading

Batch independent terminal calls in the same response (parallel) rather than sequentially. This was verified end-to-end on 2026-09-20: aggregator run, 7 DB/process checks, monitoring insert, knowledge_bridge escalation, and A2A file clearing all completed with terminal only.

### Step 1: Check table existence in BOTH databases first

The 4 monitoring tables may exist in `ecosystem_central` even when absent from `altair`. **Do not declare a table "missing" until you have checked both databases.**

```sql
-- altair
SELECT COUNT(*) FROM information_schema.tables
WHERE table_schema='public' AND table_name IN ('production_hourly', 'pipeline_throughput', 'pipeline_health', 'velocity_events');
-- ecosystem_central
SELECT COUNT(*) FROM information_schema.tables
WHERE table_schema='public' AND table_name IN ('production_hourly', 'pipeline_throughput', 'pipeline_health', 'velocity_events');
```

If a table is absent from `altair` but present in `ecosystem_central`, route all queries to `ecosystem_central` directly — PostgreSQL does not support cross-database references. A monitoring entry claiming "TABLE DROPPED" while the table exists in `ecosystem_central` is a **stale monitoring claim, not a real outage**. Log the discrepancy, do not panic-report. This was confirmed on 2026-09-20: `altair.public` reported all 4 tables missing, but the check stopped there — the `ecosystem_central` side was never verified, so the "missing" conclusion remained unproven. See `references/health-check-2026-09-20.md`.

### Step 2: Map timer → service → script
```bash
systemctl cat pipeline-healthcheck.service | grep ExecStart
```
⚠️ **PITFALL**: `pipeline-healthcheck.timer` runs `pipeline_watchdog.py` — NOT `pipeline_healthcheck.py`. The checker may have NO scheduler at all.

### Step 3: Check for cron entry
```bash
grep -r "pipeline_healthcheck" /etc/cron.d/ /etc/crontab /var/spool/cron/ 2>/dev/null
```
No output → no scheduler. #1 root cause.

### Step 4: Run checker manually, add cron (Brian's approval for /etc/cron.d/)
```bash
python3 /home/successbrian/scripts/pipeline_healthcheck.py
```

### Step 5: Backfill DB entry while waiting for cron
```sql
INSERT INTO pipeline_health (check_time, period, total_new_names, sources_active, sources_error, alert_triggered, alert_reason)
VALUES (NOW(), 'manual', 0, 8, 2, true, 'Cron stall since [date]. Manual snapshot.');
```

## Common Findings

| Finding | Meaning | Fix |
|---------|---------|-----|
| No cron entry | Timer runs different script | Add cron for pipeline_healthcheck.py |
| Vera "inactive" but running | Script checks systemd only | Cross-verify: `pgrep -f vera_enricher` |
| Cross-DB query fails | PostgreSQL no cross-DB refs | `psql -d ecosystem_central` |
| AnythingLLM not on 3001 | Default port is 3000 | Check `curl http://127.0.0.1:3000/` first |
| Velocity aggregator all-zero | All 4 streams at $0.00 = revenue pipeline dead | Check deals desk, oliabo status, requires Brian decision |
| monitoring_system_health stale >30min | Monitoring cron gap | Trace cron config, restart health check cycle |
| 4 monitoring tables missing | production_hourly, pipeline_throughput, pipeline_health, velocity_events dropped from schema | Restore from backup or recreate schema — blocks all monitoring |
| Process running but systemd inactive | vera_enricher, thatsthem-scrapers running manually | Supervise via systemd or risk dying on session end |

## Silent-Stall Diagnosis (worker "active" but writing zero)

The deadliest stall shape: a service is `active (running)` and logging, but its real output
count is **0**. Three recurring root causes (full case study in `references/msv-scraper-debug-2026-09-30.md`):

### 1. Daemon's child process died, parent keeps running (no self-heal)
- Symptom: 12 scrapers all `active (running)` but `ps aux | grep -i <child> | wc -l` = **0**.
  Logs spam `Browser.new_context: Target page, context or browser has been closed`.
- Root cause: restart/liveness guard is dead code — e.g. `context_count` set+checked but
  **never incremented**, and no `is_connected()` liveness check in the loop.
- Fix: add `not browser.is_connected()` to the restart condition, wrap `browser.close()` in try/except.
- Note: Playwright `browser.is_connected()` is a **sync** method returning bool (no `await`).

### 2. Orphaned mapping rows → FK violation → transaction-abort cascade
- A dedupe/merge/delete job removes rows from a primary table but leaves a mapping table
  (e.g. `verified_profile_map`) pointing at the dead IDs.
- On re-encounter, the code returns the dead ID, and every child-table INSERT fails with
  `violates foreign key constraint "<table>_<id>_fkey"`.
- **The amplifier**: write helpers using `except Exception: pass` with **no `conn.rollback()`**.
  One failed INSERT aborts the psycopg2 transaction, so every later statement fails with
  `current transaction is aborted, commands ignored until end of transaction block` — killing
  the task-completion step too, so tasks reset → re-claimed → infinite loop.
- **Key rule**: `current transaction is aborted` is ALWAYS a cascade. Find the FIRST error in
  the postgres log (`sudo grep -A2 "violates foreign key" /var/log/postgresql/*.log`), not the
  cascade in the app log.
- Fix: JOIN-validate the primary table in the existing-mapping SELECT (so orphans aren't
  returned), DELETE the dead mapping before create-new; add `conn.rollback()` in every `except`.

### 3. Nonexistent column in INSERT (masked by bug 2)
- A create-new path can reference a column that no longer exists. It stays hidden until the
  earlier bug is fixed and the path is finally exercised. Always `\d <table>` before trusting
  a column name.

## ⚠️ PITFALL: systemctl restart Hangs on Dead-Child Graceful Shutdown

`systemctl restart` blocks while a service's SIGTERM handler waits for the current cycle —
if the child process (browser/worker) is already dead, the shutdown hangs and the unit stays
`deactivating` forever. Fix sequence:
```
systemctl kill -s SIGKILL <unit>   # may print "Failed to signal auxiliary processes" — ignore
systemctl reset-failed <unit>
systemctl start <unit>
```
Also: **`pkill -f "pattern"` self-match footgun** — if the pattern appears in your own shell's
command line, `pkill -f` kills its own shell (exit -9). Use `pgrep -af` to list first, then
kill by PID.

## ⚠️ PITFALL: Mixed Freshness Across Monitoring Tables
Monitoring tables do NOT all share the same freshness level. During a Sep 19 2026 health check, `pipeline_throughput` had a snapshot 1 minute old while `pipeline_health` was 41 hours stale and `production_hourly` was ~90 minutes old. A blanket "monitoring is stale" based on one table masks actively updating data in another. **Always check each table's MAX timestamp independently:**
- `pipeline_throughput`: `MAX(snapshot_at)`
- `production_hourly`: `MAX(hour_bucket)`
- `pipeline_health`: `MAX(check_time)`

Report their staleness separately in health check entries.

## ⚠️ PITFALL: Stale Monitoring Masquerades as Healthy
The velocity_aggregator.py script may run successfully (exit 0) while returning all-zero streams across all 4 revenue categories (affiliate, content, real_estate, training). A successful run does NOT mean healthy — it means the pipeline is dead. Always check the output values, not just exit code.

## Velocity Aggregator Diagnostics

When velocity_aggregator.py --daily reports all-zero:
1. Check deals table for stalled deals (dealsdesk pipeline)
2. Check oliabo status (down = no leads flowing)
3. Verify Sonic endpoint health (connection refused = local llama-server down)
4. Escalate to Brian — revenue pipeline decisions require human input

⚠️ **Consecutive zeros confirm death**: Two runs within 15 minutes both returning all-zero eliminates timing miss as a cause. See `references/velocity-aggregator-diagnostics.md` for full checklist.

## ⚠️ PITFALL: monitoring_system_health Has Different Schemas Per Database
`monitoring_system_health` exists in BOTH `altair` and `ecosystem_central` but with different columns:
- **altair**: (id, check_name, status, **details JSONB**, checked_at)
- **ecosystem_central**: (id, system_name, check_name, status, **value, threshold, message**, checked_at)

Always check `\d monitoring_system_health` before INSERT/SELECT. Inserting altair-style columns into ecosystem_central (or vice versa) will error. Log results to BOTH databases — they serve different monitoring layers.

## ⚠️ PITFALL: Shell Escaping Breaks JSONB Inserts
Inline `psql -c` with JSONB strings containing spaces gets parsed as multiple shell arguments. **Fix**: Write the SQL to a file and use `psql -f` instead of inline `-c`.

## ⚠️ PITFALL: Stale Monitoring Claims vs Actual Table Existence
Monitoring entries in `altair.public.monitoring_system_health` may claim tables are "DROPPED" or "MISSING" when they actually exist in `ecosystem_central`. The monitoring layer and data layer can disagree. **Always verify table existence in the routed DB** (`ecosystem_central`) before reporting a table as dropped:
```sql
SELECT COUNT(*) FROM ecosystem_central.public.velocity_events;  -- was reported as DROPPED, actually has 25 rows
```
If a monitoring entry says "TABLE MISSING" but the table exists in ecosystem_central, the monitoring entry is stale/wrong — log the discrepancy, not a panic report. See `references/health-check-2026-09-20.md` for a verified example.

## ⚠️ PITFALL: Meta-Stall — When the Monitor Checks a Table That Doesn't Exist
If `pipeline_health` table is dropped/missing, the cron job that writes to it produces NO entries (silently fails or never fires successfully). This creates a self-reinforcing stall: no entries → monitoring_system_health gets stale → no one notices the cron is dead → pipeline stays unmonitored. **This pattern persisted 7+ days (Sep 11–18) before being caught.** The 4 tables (`production_hourly`, `pipeline_throughput`, `pipeline_health`, `velocity_events`) were all missing simultaneously.
- **Detection**: After any health check cycle, run `SELECT COUNT(*) FROM pipeline_health WHERE check_time > NOW() - INTERVAL '1 hour';` — if 0, the table either has no data OR doesn't exist. Verify existence: `SELECT COUNT(*) FROM information_schema.tables WHERE table_name='pipeline_health';`
- **If table doesn't exist**: Create it or restore from backup immediately. Without it, ALL pipeline monitoring is blind.
- **When all 4 monitoring tables are missing simultaneously**: This is a schema-level catastrophe, not a cron issue. Focus on table recreation, not cron debugging. See `references/monitoring-meta-stall.md` for the observed pattern.

## ⚠️ PITFALL: v4Pro Balance Table Missing — Cron Reports Success While Script Fails

`successbrian_os.v4pro_balance_history` was silently dropped from `ecosystem_central`. The cron job `v4pro-state-checker` (every 30 min, no_agent=true) continued reporting status=`ok` and `last_error: None` while the script was actually failing with exit code 1. **Cron state can lie** — always verify by running the script manually:

```bash
python3 /home/agents/workspace/v4pro_state_checker.py
# Expected: "recorded: available=True usd=XX.XX"
# Broken: "ERROR: table write failed" or "ERROR: DEEPSEEK_API_KEY not found"
```

**Detection**: If the last row in `v4pro_balance_history` is stale (>1 hour) but cron shows `ok`, check table existence:
```sql
SELECT * FROM successbrian_os.v4pro_balance_history ORDER BY id DESC LIMIT 1;
-- If table doesn't exist: CREATE TABLE IF NOT EXISTS (see references/v4pro-balance-table-missing.md)
```

**Fix**: Recreate the table (schema in reference doc) and verify script runs cleanly. The cron job will resume automatically.

**Prevention**: When any cron job's output data is missing/stale despite `last_status: ok`, manually execute the script to distinguish "table broken" from "cron misreporting".

## Standard Health Check Protocol
When running a full ecosystem health check, execute in this order:
1. **velocity_aggregator.py --daily** — refresh velocity metrics first
2. **6 system checks** (see skill for individual queries)
3. **Log results** to both `monitoring_system_health` tables (different schemas!)
4. **Escalate** critical issues via knowledge_bridge (target='meghan-alpha') and clear A2A alerts
5. **Verify inserts** — confirm monitoring_system_health entry landed (check_count=1, fresh timestamp), KB escalation confirmed in knowledge_bridge, A2A-OUTBOX.md written. Silent KB push failures are real — verify separately. See `references/health-check-2026-09-19.md` for a complete verified example.

## Pre-Flight
1. Run `velocity_aggregator.py --daily` to refresh velocity metrics
2. Check Brian's schedule: `bash /home/agents/workspace/scripts/check_brian_schedule.sh now`
3. Read `~/.a2a-alert` — if exists, read `~/A2A-INBOX.md`, then clear both files after reading
4. **Verify A2A hub has agents**: `curl -s -X POST "http://127.0.0.1:18087/" -H "Content-Type: application/json" -d '{"jsonrpc":"2.0","method":"agents/list","id":1}'` — if `"agents": {}`, expect A2A delivery failure; escalate via knowledge_bridge only

## Escalation Pattern

When pipeline health is CRITICAL, escalate via TWO channels:
1. **knowledge_bridge** to meghan-alpha: INSERT INTO knowledge_bridge (target, source, message) VALUES ('meghan-alpha', 'altair', '[CRITICAL ESCALATION] ...')
2. **A2A-OUTBOX.md**: Append to /home/successbrian/A2A-OUTBOX.md with timestamped entry including: check_time, critical_issues list, warnings, process statuses, action_required list

Do NOT write to /home/successbrian/.hermes/profiles/altair/a2a-alert — that is for INCOMING A2A messages only. Outgoing escalations go to A2A-OUTBOX.md.

## ⚠️ PITFALL: A2A Hub May Have Zero Registered Agents

The A2A hub may return `"agents": {}` (empty — no agents registered). This happened Sep 18 2026 when the hub was completely empty for hours. In this state, A2A delivery is IMPOSSIBLE — no peer agents exist to receive messages.

**Detection**: `curl -s -X POST "http://127.0.0.1:18087/" -H "Content-Type: application/json" -d '{"jsonrpc":"2.0","method":"agents/list","id":1}'` — if `"agents": {}`, A2A is dead.

**Fix**: When A2A hub is empty, knowledge_bridge becomes the SOLE escalation channel. Still write to A2A-OUTBOX.md for completeness (agents may reconnect), but do NOT wait for A2A delivery. Proceed with knowledge_bridge only.

**Pre-check**: Before running a health check, verify A2A hub has agents. If `"agents": {}`, skip A2A steps entirely and escalate exclusively via knowledge_bridge (target='meghan-alpha'). Check `~/.a2a-alert` for Mavity watchdog entries as a secondary signal — these remain valid even when the hub is empty.

## ⚠️ PITFALL: Secondary Detection May Fire When Main Monitor Doesn't
If pipeline_health cron is stalled, the Mavity watchdog may still fire independent alerts (process down, funds depleted, etc.). These ARE valid signals — don't dismiss them just because pipeline_health is silent. Check `~/.a2a-alert` for Mavity watchdog entries as a cross-check.

## ⚠️ PITFALL: Silent KB Push Failures
Pipelines that push to `public.knowledge_bridge` often wrap inserts in `try/except` that catches all exceptions but only prints them. The pipeline completes successfully (exit 0) while the KB message never arrives. Affected: `sb_unified_financial_report.py` (lines 183-184).
- **Impact**: Report file exists, data is fresh, but Brian/Meghan never received the KB notification.
- **Detection**: After any report push, verify separately: `SELECT COUNT(*) FROM public.knowledge_bridge WHERE message LIKE '%[Report Name]%' AND created_at > NOW() - INTERVAL '1 hour';`
- **Fix pattern**: Log KB push result explicitly (success/failure + error detail) before the try/except swallows it.

## Cross-Database Query Pattern

PostgreSQL does NOT support cross-database references. Always connect directly: WRONG → `psql -d altair -c "SELECT * FROM ecosystem_central.public.tablename";` CORRECT → `psql -d ecosystem_central -c "SELECT * FROM public.tablename";`

See `references/table-database-map.md` for the complete table-to-database mapping and quick-connect patterns. KEY FACT: `pipeline_health`, `production_hourly`, and `pipeline_throughput` live in `ecosystem_central`; `monitoring_system_health` lives in `altair`; `velocity_events` is DROPPED.

## Verification

See `references/ecosystem-health-queries.md` for outbox monitoring SQL patterns used in :30 ecosystem checks.

See `references/financial-pipeline-verification.md` for market marker pipeline verification (marker counts, dedup, KB delivery).

See `references/velocity-aggregator-diagnostics.md` for velocity_aggregator.py all-zero diagnostic procedure.

See `references/monitoring-meta-stall.md` for the self-reinforcing monitoring stall pattern (table dropped → cron silent → no alerts).

See `scripts/pipeline-health-verify.sh` for a 9-point ad-hoc verification checklist that confirms DB entries, file state, process status, and escalation delivery after every health check cycle.

See `references/health-check-2026-09-19.md` for a live pipeline health check execution report: monitoring freshness per table (pipeline_throughput 2min vs pipeline_health 46h stale), process supervision status, velocity_aggregator all-zero confirmation, and escalation delivery results (KB + A2A-OUTBOX).

See `references/v4pro-balance-table-missing.md` for the v4pro_balance_history table-missing pattern: cron job reports success while script silently fails because target table was dropped.

See `references/msv-scraper-debug-2026-09-30.md` for the MSV scraper silent-stall case study: three stacked bugs (dead browser with no self-heal, orphaned verified_profile_map → FK-violation → transaction-abort cascade, nonexistent `source` column) plus the diagnostic sequence and operational pitfalls (systemctl restart hang, pkill self-match).

See `references/enrichment-schema-mismatch.md` for the enrichment-heartbeat schema mismatch: script queries nonexistent `enrichment_state` column (actual schema uses `enriched_at` + `occupation`), causing 678 throughput entries with 0 records enriched.