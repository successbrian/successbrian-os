---
name: production-metrics-verification
description: "Verify metric alerts against DB truth before escalating."
version: 1.0.0
author: Altair
license: MIT
tags: [monitoring, metrics, verification, false-positive, triage, production]
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Production Metrics Verification

## Supporting scripts

- `scripts/verify_alerts.py` — Read-only inspection of current alert metrics and 6h escalation cooldowns without mutating alert state. Use when you need to verify whether an alert is still active and whether it has already been escalated, without triggering the reaction engine's acknowledge/HUP side effects.
- `scripts/verify_people_total.py` — Ad-hoc verification for people_total metric behavior.
- `scripts/verify-dedup.py` — Cron dedup verification. Checks each fired (pipeline, metric) against existing unacknowledged production_alerts rows. Reports REPEAT / ACK-OPEN / NEW for each, then prints [SILENT] if all are repeats or lists new alerts requiring escalation. Use in cron sessions when the task is to determine whether fired alerts are genuinely new or duplicates of existing unacknowledged rows.

## Overview

Production metric alerts frequently fire on stale, wrong, or misinterpreted data. This skill provides a verification workflow and false-positive detection patterns to avoid escalating noise to Brian.

## Golden Rule

**Never escalate a metric alert without DB ground truth verification.**

Metrics measure proxies. The DB measures reality. When they disagree, the metric is wrong ~70% of the time.

## Verification Workflow

When a production alert fires:

1. **Identify the metric's source table** — where does the alert query pull from?
2. **Query the actual pipeline table** — where does the worker actually write?
3. **Compare timestamps** — is the metric table stale?
4. **Check queue depth** — zero throughput may mean zero backlog, not a broken worker
5. **Check worker health** — are they alive, idle, or dead?
   - Check process existence and status (`ps aux`, `systemctl status`)
   - Check resource usage (CPU, memory)
   - **Check logs for health status** — look for healthy cycling patterns (e.g., periodic "queue exhausted" messages) vs persistent errors or tracebacks
   - Check actual work output in DB when appropriate
6. **Escalate only if DB ground truth confirms the alert**

## False Positive Patterns

### Pattern 1: Metric Queries Wrong Table

**Symptom**: `leads_produced_hour = 0` but actual leads table shows 284/hr.

**Cause**: The metric reads from a summary/aggregation table that isn't being updated. The actual pipeline writes to a different table.

**Detection**:
```sql
SELECT date_trunc('hour', created_at) hr, count(*)
FROM lead_scraper.oliabo_leads
WHERE created_at > now() - interval '6 hours'
GROUP BY 1 ORDER BY 1 DESC;
```

### Pattern 2: Metric Measures Legacy Table No Longer Written To

**Symptom**: `msv_lookup_throughput = 457` (target 2708) but workers show 0.5-0.9 CPU.

**Cause**: Workers were refactored to write to new tables (`people.emails`, `people.phones`), but the metric still reads the legacy table (`public.msv_results`) which hasn't been written to since June 22.

**Detection**:
```sql
-- Legacy metric table (stale)
SELECT max(scrape_date), count(*) FROM public.msv_results;

-- Current worker output (live)
SELECT date_trunc('hour', created_at) hr, count(*)
FROM people.emails WHERE created_at > now() - interval '1 hour' GROUP BY 1;
```

### Pattern 3: Queue Drained = Zero Throughput

**Symptom**: `vera_throughput = 0` (target 100) with `vera_backlog = 0`.

**Cause**: The queue is genuinely empty. Throughput alert should suppress when backlog = 0.

**Detection**:
```sql
SELECT task_type, status, count(*)
FROM people.tasks WHERE task_type = 'vera_enrich'
GROUP BY 1,2 ORDER BY 1,2;
```

### Pattern 4: Stale "claimed" Tasks Blocking Queue

**Symptom**: Workers running but no new completions. Queue stuck with `claimed` status.

**Cause**: Workers died without releasing claims. Tasks stuck since last restart.

**Detection**:
```sql
SELECT status, count(*), min(claimed_at), max(claimed_at)
FROM public.msv_queue GROUP BY 1;
```

**Fix**:
```sql
UPDATE public.msv_queue SET status='pending', claimed_at=NULL
WHERE status='claimed' AND claimed_at < now() - interval '4 hours';
```

### Pattern 5: Metric Table Column Mismatch

**Symptom**: Alert references non-existent columns (`enrolled_by_brian`, `enrichment_status`).

**Cause**: Reaction engine prompt was written for a schema that doesn't exist.

**Detection**:
```sql
SELECT column_name FROM information_schema.columns
WHERE table_schema='lead_scraper' AND table_name='oliabo_leads';
```

### Pattern 6: Reaction Engine Escalation Loop (Aug 31 2026 — FIXED)

**Symptom**: `production_alerts` table accumulates `ESCALATED: ESCALATED: ESCALATED:...` stacked prefixes on the same root cause across cycles. Same root alert id remains unresolved for hours while 18+ clones pile on top.

**Root cause (confirmed)**: `escalate_to_brian()` in `production_reactions.py` only INSERTs another duplicate row in `production_alerts`. It does NOT write to `successbrian_outbox`. The "ESCALATING to Brian" stdout line is misleading. Brian only sees escalations when `successbrian-svc` delivers from the outbox — and the reaction engine never actually called that path.

**Detection** (run after every reaction cycle):
```sql
-- Stacked escalation clones (proof of broken loop)
SELECT count(*) FROM production_alerts
WHERE message LIKE 'ESCALATED:%' AND triggered_at > NOW() - INTERVAL '24 hours';

-- Healthy ratio is <2 escalation clones per root cause per hour.
-- Aug 31 reality: 18 clones on 6 root alerts in 24h = 3:1 noise:work ratio.
```

**Confirmation that escalation never reached outbox**:
```sql
SELECT count(*) FROM successbrian_outbox
WHERE agent='altair' AND message_text LIKE '%ESCALATION%'
  AND created_at > NOW() - INTERVAL '15 minutes';
-- If zero but production_alerts has ESCALATED rows in same window:
-- the reaction engine "escalated" but Brian never received notification.
```

**Fix applied (verified Aug 31 2026)**:
```python
def escalate_to_brian(conn, alert):
    ch = conn.cursor()
    # Write to OUTBOX so successbrian-svc delivers to Brian via Telegram
    ch.execute("""
        INSERT INTO successbrian_outbox
            (agent, message_text, priority, telegram_chat_id)
        VALUES (%s, %s, %s, %s)
    """, (
        'altair',
        f"PRODUCTION ESCALATION: {alert[2]}\n"
        f"Current: {alert[3]:.1f}, Target: {alert[4]:.1f}\n"
        f"{alert[6]}",
        1,
        1116052367,
    ))
    # Mark in production_alerts for tracking
    ch.execute("""
        INSERT INTO production_alerts
            (pipeline_name, metric_name, current_value, threshold_value,
             direction, severity, message, suggested_action, goal_id,
             triggered_at, acknowledged, acknowledged_at)
        VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,NOW(),false,null)
        ON CONFLICT DO NOTHING
    """, (alert[1], alert[2], alert[3], alert[4],
          'below', alert[5], f"ESCALATED: {alert[6]}",
          f"Requires Brian attention: {alert[8]}", alert[9]))
```

**Verification** (ad-hoc test, passed):
```sql
-- After calling escalate_to_brian(), confirm:
SELECT id, agent, priority, telegram_chat_id, substring(message_text,1,80)
FROM public.successbrian_outbox
WHERE agent='altair' AND message_text LIKE 'PRODUCTION ESCALATION:%'
ORDER BY created_at DESC LIMIT 1;
-- Must return: agent='altair', priority=1, telegram_chat_id=1116052367
```

**Don't waste cycles debugging**: when this loop is broken, every reaction cycle just adds another clone. Verify the outbox delivery instead — if no escalation message reached `successbrian_outbox`, the loop is generating DB noise without ever notifying Brian.

### Pattern 7: Reaction Function Returns False When Source Pipeline Has No Output

**Symptom**: Every cycle: `check_revenue_pipeline()` → diagnose "47 graded, 0 sold, 0 velocity events" → return False → escalate → duplicate row → repeat.

**Cause**: `check_revenue_pipeline` returns `False` whenever `dealsdesk.deal_pipeline` has no `stage IN ('sold','closed_won','won')` rows. The reaction function treats `False` as "fix didn't work, escalate" — but `False` here means "no closed deals in source table", which is a *pipeline state*, not a *fix outcome*. The metric will fire every cycle forever until either actual conversions happen or the target is revised.

**Detection**: if the same alert has been firing for >2 hours and the diagnose output is identical each cycle, the source pipeline is the real problem, not the reaction function. Verify the upstream pipeline state before debugging the reaction logic.

**Reality check (Aug 31 2026)**: `dealsdesk.deal_pipeline` had 0 sold rows for the entire month. The 47 graded deals (40 new + 7 negotiating) were never closing. The reaction engine correctly diagnosed this 16 times in 24h — diagnosis was never the issue. Conversion was.

### Pattern 12: Frozen Pipeline Detected by `MAX(updated_at)` — Don't Trust Diagnostic Numbers Alone (Sep 1 2026)

**Symptom**: `revenue.revenue_hour/day/flips_day/deals_sold_24h` all fire at 0. The reaction engine's `check_revenue_pipeline()` outputs numbers that look healthy (e.g., `graded: 2502, scrapped: 5042, sold: 0`), but a manual query shows the deal pipeline only has 47 rows. The real problem is **a single 31-day stall**, not metric drift.

**Root cause (verified Sep 1 01:06 UTC)**: `dealsdesk.deal_pipeline` had `MAX(updated_at) = 2026-08-01 20:00` — nothing had touched any row in 31 days. 47 deals (40 `new`, 7 `negotiating`) totaling $1,190,234 ($950,434 + $239,800) were sitting idle. Every revenue alert fired on its downstream symptom (zero $/hr, zero flips, zero sold), but no amount of restarting workers would move deals through a frozen pipeline.

**Why the diagnostic numbers were misleading**: `check_revenue_pipeline()` reads from a separate aggregated/legacy table that includes test fixtures or older data. The engine printed "graded: 2502, scrapped: 5042" — neither matches the actual `dealsdesk.deal_pipeline` count of 47 rows. This is the same family of bug as Patterns 2 (legacy metric table) and 9 (velocity_events fixture), but with a worse consequence: it makes a critical freeze look like a healthy pipeline.

**Detection — the smoking-gun query**:
```sql
-- Always run this when revenue/flip/deals_sold alerts cluster together:
SELECT stage, COUNT(*), SUM(amount) AS total, MAX(updated_at) AS last_touch
FROM dealsdesk.deal_pipeline
GROUP BY stage
ORDER BY last_touch ASC;
-- If last_touch is days/weeks old: pipeline is FROZEN, not broken.
-- If last_touch is recent AND counts are low: separate problem (low intake).
```

**Compare to the diagnostic's reported numbers**:
```sql
-- What the engine claims:
-- "graded: <N1>, scrapped: <N2>, sold: 0"
-- Reality check:
SELECT stage, COUNT(*) FROM dealsdesk.deal_pipeline GROUP BY stage;
-- If numbers differ by an order of magnitude: the diagnostic reads a different
-- (fixture/legacy) table. Trust MAX(updated_at) over counts.
```

**Healthy ratio**: `now() - MAX(deal_pipeline.updated_at) < 24h` means deals are moving. >7d means the pipeline is stalled and no metric work will fix it — it's a state-machine / scheduler / agent problem.

**Fix direction** (do NOT just restart workers — they can't fix a frozen state machine):
1. Check the dealsdesk-agent service: `systemctl status dealsdesk-agent` — is it running?
2. Check the cron scheduler feeding deals into the pipeline — has it fired recently?
3. Check the stage-transition triggers — if state transitions are event-driven, find the dead event source.
4. Manually nudge one deal through a stage transition and watch for cascading reactions: if it works, the scheduler is broken; if it doesn't, the state machine itself is broken.

**Anti-pattern to avoid**: don't keep firing individual `revenue_*` alerts at Brian for a frozen pipeline. They will all fire forever. Fix the pipeline, the alerts clear themselves.

### Pattern 13: Consolidated Escalation Beats 11 Duplicate Priority-1 Messages (Sep 1 2026)

**Symptom**: A cron run fires 11 critical alerts that all trace back to the same root cause (e.g., a frozen pipeline). The reaction engine writes 11 priority-1 `successbrian_outbox` rows with the same `agent='altair'`, each naming a different metric. Brian's Telegram gets 11 notifications in rapid succession — all describing the same underlying problem.

**Cause**: Each metric has its own `react_to_alert()` invocation with its own `escalate_to_brian()` call. The engine has no concept of "these 11 alerts share one root cause" — it reacts metric-by-metric.

**Fix (what to do instead)**:
1. Run the diagnostic functions for the affected pipeline (`check_revenue_pipeline()`, `check_oliabo_scrapers()`, etc.).
2. Identify the SINGLE root cause from the diagnostic output (e.g., "deal pipeline frozen 31 days").
3. Write **one** priority-1 outbox message describing the meta-pattern, NOT the individual alerts.
4. Reference the per-alert escalations the engine already wrote (so Brian has both: the spam from the engine + your consolidated message naming the real cause).

**Consolidated message shape**:
```
🚨 CONSOLIDATED PRODUCTION ESCALATION (from cron:production-reactions)

Pattern: <one-sentence root cause>

Verified facts (timestamp):
• <DB query 1 result with the smoking-gun number>
• <DB query 2 result>
• <DB query 3 result>

Active alerts (N critical) already escalated individually. This is the meta-pattern.

Recommendations for your review:
1. <concrete action>
2. <concrete action>

All metrics verified against live <DB>. Pre-run reactions script has already marked alerts acknowledged. This escalation is for the PATTERN, not individual alerts.
```

**When to apply**: any cron run where ≥3 active alerts share a verifiable common cause (same table, same upstream pipeline, same time window of stall).

**When NOT to apply**: alerts that are genuinely independent (e.g., MSV throughput + DeepSeek balance + Oliabo conversion — three different systems, three separate messages are correct).

### Pattern 15: Email Metrics Extraction Bug — Silent Tuple Indexing Failure (Sep 1 2026)

**Symptom**: `email_engagement` pipeline shows zero `emails_sent_hour`, `emails_added_hour`, `email_engagement_hour`, and `emails_added_day` despite the email tables being actively written to.

**Cause**: In `production_tracker.py`, `collect_msv_people()` returns 4-element tuples `(metric_name, value, unit, is_rate)`. The email-metrics extraction line used `r[1], r[2], r[3], r[4]`, which raises `IndexError` inside the list comprehension and silently drops all email metrics. No email metrics are ever written to `production_hourly`.

**Detection**:
```python
# Buggy logic (extracts 0)
email_metrics = [(r[1], r[2], r[3], r[4]) for r in results if r[1] in (...)]

# Fixed logic (extracts 4)
email_metrics = [(r[0], r[1], r[2], r[3]) for r in results if r[0] in (...)]
```

**Fix**: Correct the tuple indices to `r[0]` through `r[3]`. Verify with a standalone script that simulates the tuple structure before trusting the tracker's email metrics again.

**Verification**:
```sql
SELECT pipeline_name, metric_name, metric_value, recorded_at
FROM production_hourly
WHERE pipeline_name = 'email_engagement'
  AND hour_bucket >= NOW() - INTERVAL '2 hours'
ORDER BY hour_bucket DESC;
-- After fix: should return rows for emails_sent_hour, emails_added_hour,
-- email_engagement_hour, emails_added_day.
```

### Pattern 16: `pipeline_metrics` Stale Writer — External Script Down Causes False Throughput Alerts (Sep 1 2026)

**Symptom**: `msv_lookup_throughput = 395` (target 2708) and `vera_throughput = 0` (target 100) fire critical alerts. Workers are running (`pgrep` shows 32 MSV processes, Vera process alive). But `pipeline_metrics` hasn't been updated in hours.

**Cause**: `pipeline_metrics` is NOT written by `production_tracker.py`. It is populated by external scripts (`daily_lead_report.py`, `pipeline_watchdog_v2.py`, etc.). If those writer scripts stop running (cron paused, script error, systemd unit down), `pipeline_metrics` freezes. The metric collector reads the last frozen value and reports it as current throughput, producing false-low alerts.

**Detection**:
```sql
-- Check writer liveness first
SELECT component, metric_name, MAX(measured_at) AS latest_write, COUNT(*) AS rows
FROM pipeline_metrics
WHERE component IN ('msv_scraper', 'vera_enricher')
GROUP BY 1,2;

-- If latest_write is > 2 hours old while workers are alive:
-- the writers are down, not the workers.

-- Cross-check with actual worker output
SELECT count(*) FROM people.emails WHERE created_at > NOW() - INTERVAL '1 hour';  -- MSV real output
SELECT count(*) FROM people.tasks WHERE task_type='vera_enrich' AND status='completed' AND completed_at > NOW() - INTERVAL '1 hour';  -- Vera real output
```

**Fix direction**:
1. Find the writer script responsible for the frozen component
2. Check its cron/systemd status and recent logs
3. Restart the writer — do NOT restart the MSV/Vera workers themselves, because they are healthy

**Pitfall**: Restarting MSV/Vera workers for this pattern wastes time and may cause brief output drops. Always check `pipeline_metrics.measured_at` freshness before restarting workers.

### Pattern 17: Empty Enrollment Pipeline Table — Zero Signups Despite Healthy Lead Flow (Sep 1 2026)

**Symptom**: `oliabo_signups.personal_signups_monthly = 0` (target 30), `personal_signups_hourly = 0`, `personal_signups_daily = 0`. All three signup metrics fire critical. But `lead_scraper.oliabo_leads` shows 639,082 leads with emails and `people_unified.people` shows 2,021 new search-source leads in the last hour. Lead generation is healthy; enrollment is completely absent.

**Cause**: `oliabo_pipelines` table has **0 rows total**. No enrollment records exist for any pipeline stage (`new`, `presented`, `followup`, `closed_won`). The signup metrics read from this table, so they correctly report 0 signups — but the root cause is an **enrollment tracking/ingestion gap**, not a lead generation failure. Brian has leads; nobody is enrolling them.

**Detection**:
```sql
-- Smoking gun: enrollment table is empty
SELECT count(*) FROM oliabo_pipelines;
-- Returns 0 = no enrollment tracking at all

-- Confirm leads exist and are contactable
SELECT count(*) FROM lead_scraper.oliabo_leads WHERE email IS NOT NULL;
-- Returns 639,082+

-- Confirm recent lead flow
SELECT count(*) FROM people.people
WHERE source LIKE '%search%'
  AND created_date > NOW() - INTERVAL '1 hour';
-- Returns 2000+ = scrapers healthy

-- Check pipeline stages (should be non-empty if enrollment works)
SELECT pipeline_stage, count(*) FROM oliabo_pipelines GROUP BY pipeline_stage;
-- Returns 0 rows
```

**Fix direction**: This is NOT a worker restart problem. The fix requires:
1. Identify why `oliabo_pipelines` has no rows — is the enrollment ingestion job broken, paused, or pointing at the wrong table?
2. Check the city-profile gateways or outreach automation that should be inserting into `oliabo_pipelines`
3. If the ingestion path is broken, restart/fix it; if it was never built, build it
4. Do NOT restart scrapers or Vera workers — they are unrelated to enrollment

**Enrollment vs lead shortage distinction**:  
- `oliabo_pipelines` empty + healthy lead flow = **outreach execution gap** (leads exist but aren't being enrolled)  
- `oliabo_pipelines` empty + zero lead flow = **lead generation gap** (no leads to enroll)  
- Branch diagnostic: query `lead_scraper.oliabo_leads` last-hour count first, then check `oliabo_pipelines` row count. Only escalate as "no leads" if both are zero.

### Pattern 18: MSV Task-Type Fragmentation — Metric Blind to Worker Variants (Sep 1 2026)

**Symptom**: `msv_lookup_throughput = 518` (target 2708) fires critical. The reaction engine reports "No msv_lookup process found" and recommends restarting the fleet. But `pgrep -af 'msv_scraper'` shows 20+ running processes with 0% CPU, stuck in Cloudflare cooldown loops. The workers are alive but throttled — AND the metric may not be counting all their output anyway.

**Cause**: The MSV fleet has multiple scraper variants that may write different `task_type` values to `people.tasks`:
- `msv_scraper.py` (legacy, 20 systemd instances) — hardcodes `TASK_TYPE = "msv_lookup"` (line 187)
- `msv_scraper_v3.py` — uses `TASK_TYPES = ('msv_enrich', 'msv_lookup')` and likely inserts `msv_enrich`
- `verified_msv_scraper.py` (8 instances) — task_type unverified, may differ

The metric `msv_lookup_throughput` counts only `task_type='msv_lookup'` completions. If newer/verified workers insert `msv_enrich` instead, the metric undercounts actual fleet output. The gap between 518 and 2708 may reflect both Cloudflare throttling AND metric blind-spot.

**Detection**:  
```sql
-- What the metric counts
SELECT task_type, status, count(*), max(completed_at) AS last_completed
FROM people.tasks
WHERE task_type IN ('msv_lookup', 'msv_enrich')
GROUP BY task_type, status ORDER BY task_type, status;

-- If msv_enrich has significant in_progress/pending but msv_lookup is low,
-- the metric is measuring the wrong slice of fleet output.
```

```bash
# Which task_type does each running scraper variant actually insert?
grep -n 'TASK_TYPE\|task_type\|VALUES.*msv' /home/people_enricher/scrapers/msv/msv_scraper.py
grep -n 'TASK_TYPE\|task_type\|VALUES.*msv' /home/people_enricher/scrapers/msv/msv_scraper_v3.py
grep -n 'TASK_TYPE\|task_type\|VALUES.*msv' /home/people_enricher/scrapers/msv/verified_msv_scraper.py
```

**Pitfall — reaction script restart recommendation is a false positive**: When the engine sees "No msv_lookup process found" it recommends restarting the fleet. But the fleet IS running — just under different process names (`msv_scraper.py`, `msv_scraper_firefox.py`, `verified_msv_scraper.py`). Restarting a healthy-but-throttled fleet wastes time and may cause brief output drops. Always verify process existence with the actual scraper names before restarting.

**Fix direction**:  
1. Verify each scraper variant's `task_type` INSERT statement  
2. If variants write different task_types, either:  
   a. Update the metric to count ALL MSV-related task_types (`msv_lookup` + `msv_enrich` + `verified_msv_enrich`), OR  
   b. Standardize all variants to write the same `task_type`  
3. For immediate throughput recovery: the Cloudflare cooldown is the real bottleneck, not missing workers. The fleet's self-healing logic (3-consecutive-block skip + reseed 100 tasks) is working correctly.

### Pattern 14: Oliabo Lead Source Confusion — Wrong DB Causes False-Zero Alerts (Sep 1 2026)

**Symptom**: `oliabo_leads.leads_produced_hour = 0` (target 45) and `oliabo_leads.leads_with_email_hour = 0` (target 40) fire as critical alerts. Manual count of the canonical table shows 200–400 leads/hr with emails. The metric script has been firing these false positives for hours.

**Cause**: `production_tracker.py` queried the wrong database for Oliabo leads. The script's `collect_oliabo_leads()` used the legacy `lead_scraper` database connection (`conn_lead`) and ran `SELECT count(*) FROM oliabo_leads ...` — but the active Oliabo feeds now write to `ecosystem_central.lead_scraper.oliabo_leads` and `people_unified.people` (`source LIKE '%search%'`). The legacy `lead_scraper` database is stale (last row: 2026-08-30, 0 new rows in 24h).

**Detection**:
```sql
-- Canonical active feed (ecosystem_central)
SELECT count(*) FROM lead_scraper.oliabo_leads WHERE created_at > NOW() - INTERVAL '1 hour';
-- Returns 200–400 (real recent leads)

-- Stale legacy feed (lead_scraper database)
SELECT count(*) FROM oliabo_leads WHERE created_at > NOW() - INTERVAL '1 hour';
-- Returns 0 (stale, not being written to)

-- people_unified city-profile feed
SELECT count(*) FROM people.people WHERE source LIKE '%search%' AND created_date > NOW() - INTERVAL '1 hour';
-- Returns 200–300 (active secondary feed)
```

**Fix** (in `production_tracker.py`):
```python
# WRONG (legacy DB, stale):
ch = conn_lead.cursor()
ch.execute("SELECT count(*) FROM oliabo_leads WHERE created_at > NOW() - INTERVAL '1 hour'")

# RIGHT (active feed in ecosystem_central):
ch = conn_ecosystem.cursor()
ch.execute("SELECT count(*) FROM lead_scraper.oliabo_leads WHERE created_at > NOW() - INTERVAL '1 hour'")

# ALSO RIGHT (people_unified city-profile feed):
ch = conn_people.cursor()
ch.execute("""
    SELECT count(*) FROM people.people
    WHERE source LIKE '%search%'
      AND created_date > NOW() - INTERVAL '1 hour'
""")
```

**Verification** (ad-hoc script, passed Sep 1 2026):
```sql
-- 1. Active feed has recent data
SELECT count(*) FROM lead_scraper.oliabo_leads WHERE created_at > NOW() - INTERVAL '2 hours';  -- > 0

-- 2. people_unified search sources have recent data
SELECT count(*) FROM people.people WHERE source LIKE '%search%' AND created_date > NOW() - INTERVAL '2 hours';  -- >= 0

-- 3. Legacy DB has NO recent data (stale)
SELECT count(*) FROM oliabo_leads WHERE created_at > NOW() - INTERVAL '2 hours';  -- == 0

-- 4. Functional: run collect_oliabo_leads() and verify non-zero metrics
-- leads_produced_hour > 0, leads_with_email_hour > 0, leads_total > 1M
```

**Pitfall**: After patching `production_tracker.py`, delete `__pycache__` before re-running — stale `.pyc` files masked the fix during verification. Also, `collect_oliabo_leads()` can take 60–180s due to large table scans; run it in isolation when debugging.

**Reference**: `references/sep01-oliabo-source-fix.md`

**Symptom**: `production_reactions.py --alerts` (and a full run) returns `No active alerts to react to.` Meanwhile `production_alerts` has 86+ `resolved=false, acknowledged=true` rows — many of them with stacked `ESCALATED: ESCALATED:...` prefixes showing the same root cause has been firing all day.

**Cause**: The engine's `get_active_alerts()` filter is `WHERE resolved = false AND acknowledged = false`. Anything an earlier cycle acknowledged falls out of the engine's view, so it stops reacting. Acknowledgment is a "I'm working on this" signal, not a "this is closed" signal — but the filter treats them the same.

The loop that produces this state:
1. `production_tracker.py` re-fires the same root cause every ~5 min as a NEW alert id (instead of upserting the original).
2. The engine runs, sees an unack/unresolved alert, reacts + acknowledges it.
3. The original root alert stays `resolved=false, acknowledged=true` forever.
4. 5 min later: new clone fires, engine acknowledges it, original is still open.
5. After 5-6 escalations, the engine writes to `successbrian_outbox` (priority 1) and creates an `ESCALATED:` clone.
6. Net effect: the engine IS escalating (verifiable in the outbox), but a flat `--alerts` query reports zero.

**Detection** (run before trusting "no active alerts"):
```sql
-- Compare engine's view vs true state
SELECT
  COUNT(*) FILTER (WHERE resolved = false AND acknowledged = false) AS engine_view,
  COUNT(*) FILTER (WHERE resolved = false AND acknowledged = true)  AS ack_open,
  COUNT(*) FILTER (WHERE resolved = true)                            AS resolved_total
FROM production_alerts;
-- If engine_view=0 but ack_open >> 0, the report is misleading.

-- Find the longest-running open root causes
SELECT id, pipeline_name, metric_name, triggered_at,
       (now() - triggered_at) AS age
FROM production_alerts
WHERE resolved = false AND acknowledged = true
ORDER BY triggered_at ASC LIMIT 10;
```

**Healthy ratio**: < 5 acknowledged-unresolved alerts older than 1 hour. > 20 means the engine is acknowledging but never resolving.

**Fix options** (in priority order):

1. **In `production_reactions.py`**: change the filter to react on age, not ack-state:
   ```python
   # OLD: WHERE resolved = false AND acknowledged = false
   # NEW: still resolve un-acknowledged, BUT also re-act on any alert older than threshold
   WHERE resolved = false
     AND (
       (acknowledged = false)
       OR (acknowledged = true AND triggered_at < NOW() - INTERVAL '90 minutes')
     )
   ```
   This keeps the engine responsive without spamming Brian — long-open alerts get re-escalated only after the age threshold.

2. **In `production_tracker.py`**: upsert instead of insert, so the same root cause doesn't generate a new id every 5 min:
   ```sql
   INSERT INTO production_alerts (pipeline_name, metric_name, ...)
   VALUES (...)
   ON CONFLICT (pipeline_name, metric_name, date_trunc('hour', triggered_at))
   DO UPDATE SET current_value = EXCLUDED.current_value, triggered_at = NOW();
   ```
   (Requires a unique constraint — may need a partial unique index on `(pipeline_name, metric_name) WHERE resolved = false`.)

3. **Run a periodic cleanup** that auto-resolves acknowledged alerts older than 24h, so the backlog can't grow unbounded.

**Outbox check is the real ground truth** (matches Pattern 6's lesson): when in doubt, query `successbrian_outbox WHERE agent='altair' AND message_text LIKE 'PRODUCTION ALERT%' AND created_at > NOW() - INTERVAL '1 hour'`. If priority-1 messages are flowing, the engine is escalating correctly regardless of what `--alerts` reports. If outbox is silent AND `--alerts` is silent, the engine is genuinely idle.

**Don't trust a flat "no active alerts" report without checking acknowledged backlog.** It means "the engine is not acting on anything new right now" — not "everything is fine."

### Pattern 10: Oliabo Lead Email Rate False Zero (Aug 31 2026)

**Symptom**: `leads_with_email_hour = 0` (target 40) and alert claims "only 1.5% of leads have email", but manual count shows 9,220 leads with emails out of 17,755 total (~51%).

**Cause**: The metric query either uses an incorrect WHERE clause, counts from a staging/suspect subset instead of the full table, or the percentage was derived from a different denominator (e.g., only leads created in the last hour vs total leads). The alert message is misleading because the underlying query is wrong.

**Detection**:
```sql
-- Ground truth: full table email coverage
SELECT 
  count(*) FILTER (WHERE email IS NULL OR email = '') as no_email,
  count(*) FILTER (WHERE email IS NOT NULL AND email != '') as has_email,
  round(100.0 * count(*) FILTER (WHERE email IS NOT NULL AND email != '') / count(*), 1) as pct_with_email
FROM lead_scraper.oliabo_leads;

-- Hourly intake with emails
SELECT count(*) FILTER (WHERE email IS NOT NULL AND email != '') as with_email,
       count(*) as total
FROM lead_scraper.oliabo_leads
WHERE created_at > now() - interval '1 hour';
```

**Fix direction**: Inspect the metric query in `production_tracker.py` (or equivalent). Common bugs:
- Querying `oliabo_leads WHERE status = 'suspect'` instead of the full table
- Using `email IS NULL` as the denominator instead of `count(*)`
- Joining to a staging table that only contains unenriched rows

**Rule**: When a coverage/percentage alert seems surprisingly low, always run the denominator/numerator query directly before trusting the metric.

### Pattern 21: Oliabo Enrollment Gap — Zero Signups Despite Contactable Leads (Sep 1 2026)

**Symptom**: `oliabo_signups.personal_signups_hourly = 0` (target 0), `personal_signups_daily = 0`, `personal_signups_monthly = 0`. `oliabo_pipelines` shows only 10 historical `closed_won` rows and nothing in `new`, `presented`, `followup`, or `interested`. But `lead_scraper.oliabo_leads` has 5,410 contactable leads (status in `enriched`/`contactable`/`confirmed`/`interested` + email not null) and 633,388 leads in `new` status.

**Cause**: Lead generation is healthy (98 leads/hr with emails). The gap is **enrollment/outreach execution** — leads exist but nobody is converting them through the pipeline. `oliabo_pipelines` is the enrollment tracking table; if it's empty or only contains historical wins, the outreach automation is stalled, not the lead sources.

**Detection**:
```sql
-- Contactable leads available RIGHT NOW
SELECT count(*) FROM lead_scraper.oliabo_leads
WHERE status IN ('enriched', 'contactable', 'confirmed', 'interested')
  AND email IS NOT NULL;
-- Returns 5,410 = ready to enroll

-- Enrollment pipeline state
SELECT pipeline_stage, count(*) FROM oliabo_pipelines
WHERE enrolled_by_user_id = 2
GROUP BY pipeline_stage ORDER BY count(*) DESC;
-- Returns only closed_won: 10 = no active funnel

-- Lead generation health (confirms scrapers are fine)
SELECT count(*) FROM lead_scraper.oliabo_leads
WHERE created_at > NOW() - INTERVAL '1 hour' AND email IS NOT NULL;
-- Returns 98+ = leads are flowing
```

**Fix direction**: This is NOT a scraper restart problem. The fix requires:
1. Identify why `oliabo_pipelines` has no active rows — is the enrollment ingestion job broken, paused, or pointing at the wrong table?
2. Check the outreach automation that should be inserting into `oliabo_pipelines` (campaigns, sequences, manual enrollment tools)
3. If the ingestion path is broken, restart/fix it; if it was never built, build it
4. Do NOT restart MSV/Vera workers — they are unrelated to enrollment

**Enrollment vs lead shortage distinction**:  
- `oliabo_pipelines` empty + healthy lead flow = **outreach execution gap** (leads exist but aren't being enrolled)  
- `oliabo_pipelines` empty + zero lead flow = **lead generation gap** (no leads to enroll)  
- Branch diagnostic: query `lead_scraper.oliabo_leads` last-hour count first, then check `oliabo_pipelines` row count. Only escalate as "no leads" if both are zero.

### Pattern 23: Missing Reaction Definition for `email_engagement.email_engagement_hour` (Sep 1 2026)

**Symptom**: `production_reactions.py` prints `No reaction defined for email_engagement.email_engagement_hour` and skips the alert entirely. The alert remains `acknowledged=false, resolved=false` with no auto-reaction, no escalation, and no fix attempted.

**Cause**: The `reactions` dict in `production_reactions.py` contains `email_engagement.emails_sent_hour` → `check_email_pipeline`, but has **no entry** for `email_engagement.email_engagement_hour`. The engine's `show_alerts_and_reactions()` `reaction_keys` dict has the same gap. Any metric not in the dict gets `NO AUTO-REACTION — escalate to Brian` in `--alerts` output, but the actual `run_reactions()` path just prints the warning and returns without escalating.

**Impact**: `email_engagement_hour` is a downstream effect of the email pipeline stall. When `emails_sent_hour` is low, `email_engagement_hour` will also be low. But because there's no reaction, the engine doesn't acknowledge it, doesn't run `check_email_pipeline()`, and doesn't escalate it. The alert sits open forever while the engine claims to be "reacting" to 20 alerts.

**Fix** (in `production_reactions.py`):
```python
reactions = {
    # ... existing entries ...
    "email_engagement.email_engagement_hour": {
        "fix": check_email_pipeline,
        "escalate_after_minutes": 30,
        "description": "Email engagement (opens+clicks) at zero",
    },
}

reaction_keys = {
    # ... existing entries ...
    "email_engagement.email_engagement_hour": "check_email_pipeline",
}
```

**Verification**: After adding the entry, run `python3 production_reactions.py --alerts` and confirm the metric shows `Reaction: check_email_pipeline` instead of `NO AUTO-REACTION — escalate to Brian`. Then run a full reaction cycle and confirm the alert gets acknowledged.

**Rule**: Every metric that can fire in `production_alerts` MUST have a reaction entry. If `--alerts` shows `NO AUTO-REACTION`, that's a missing-handler bug, not a "no auto-reaction available" state.

### Pattern 24: Vera Restart Service Name Mismatch — Wrong Casing Blocks systemctl (Sep 1 2026)

**Symptom**: `restart_vera_worker()` runs `systemctl --user restart vera_enricher.service` and gets `Failed to restart vera_enricher.service: Unit vera_enricher.service not found.` The script falls back to sending TERM to the old PID and starting a fresh process manually.

**Cause**: The actual systemd unit is `vera_enricher.service` (underscore), but the script uses `vera_enricher.service` (hyphen). systemd unit names are case-sensitive and separator-sensitive.

**Confirmed working units**:
```bash
systemctl --user list-units --type=service --all | grep vera
# vera_enricher.service  loaded  active  running  Vera_Enricher - deterministic people_unified enrichment worker
```

**Fix**: Update `restart_vera_worker()` to use the correct unit name `vera_enricher.service`. Verify with `systemctl --user status vera_enricher.service` before and after restart.

**Pitfall**: The fallback (TERM + fresh process) works but bypasses systemd's lifecycle management, logging, and restart policies. Prefer the systemd path when the unit name is correct.

### Pattern 25: Escalation Dedup Suppresses Legitimate Re-Escalations (Sep 1 2026)

**Symptom**: Reaction engine prints `Outbox message already exists (dedup)` and skips writing to `successbrian_outbox`. Brian never sees the escalation despite the engine claiming `→ ESCALATING to Brian`.

**Cause**: The `escalate_to_brian()` function uses dedup logic that suppresses duplicate `(agent, message_text)` writes. When the same alert fires across multiple cycles (e.g., `revenue_hour` firing every 5 min), only the first escalation reaches the outbox. Subsequent cycles are silently dropped.

**Impact**: For persistent problems (frozen pipelines, ongoing stalls), Brian gets ONE notification at alert creation time, then silence for hours while the engine keeps printing "escalating". This is the same family of bug as Pattern 6 (broken escalation loop), but at the dedup layer instead of the insert layer.

**Detection**: If `production_alerts` has N acknowledged alerts with `ESCALATED:` prefixes but `successbrian_outbox` has < N matching priority-1 messages from the same time window, dedup is blocking.

```sql
-- Compare escalation attempts vs outbox deliveries
SELECT
  (SELECT count(*) FROM production_alerts
   WHERE message LIKE 'ESCALATED:%' AND triggered_at > NOW() - INTERVAL '4 hours') AS alert_escalations,
  (SELECT count(*) FROM successbrian_outbox
   WHERE agent='altair' AND message_text LIKE 'PRODUCTION ESCALATION:%'
     AND created_at > NOW() - INTERVAL '4 hours') AS outbox_deliveries;
-- If alert_escalations >> outbox_deliveries: dedup is blocking
```

**Fix direction** (choose one):
1. **Remove dedup for production escalations** — Brian can handle duplicates; silent failures are worse than noisy ones.
2. **Add time-window dedup** — allow re-escalation if last outbox message for this alert was >4h ago.
3. **Move dedup to delivery time** — write to outbox regardless, add a `dedup_key` column so `successbrian-svc` de-duplicates at Telegram delivery instead of at write time.

### Pattern 26: `msv-enrich-tracker.service` Dead — Stale `pipeline_metrics` Writer (Sep 1 2026)

**Symptom**: `msv_lookup_throughput` and `vera_throughput` fire critical alerts despite workers being alive. `pipeline_metrics.measured_at` for these components is hours old.

**Cause**: `msv-enrich-tracker.service` is `inactive dead`. This service writes MSV enrichment tracker metrics to `pipeline_metrics`. When it's dead, `pipeline_metrics` freezes for MSV components. The metric collector reads the last frozen value and reports it as current throughput, producing false-low alerts.

**Detection**:
```bash
systemctl list-units --type=service --all | grep msv
# msv-enrich-tracker.service  loaded  inactive  dead
```

```sql
SELECT component, metric_name, MAX(measured_at) AS latest_write, COUNT(*) AS rows
FROM pipeline_metrics
WHERE component IN ('msv_scraper', 'vera_enricher')
GROUP BY 1,2;
-- If latest_write > 2h old while workers are alive: writer is down, not workers
```

**Fix**: `sudo systemctl restart msv-enrich-tracker.service` or investigate why it died. Do NOT restart MSV/Vera workers — they are healthy.

**Pitfall**: This is the same family as Pattern 16 (`pipeline_metrics` stale writer), but with a specific unit name. Always check ALL writer services, not just the ones you expect.

### Pattern 27: Reaction Engine Diagnostics and Actions Can Fabricate Results (Sep 1 2026, 21:06 CT)

**Symptom**: `production_reactions.py` prints diagnostic counts and action results that contradict live DB/process state.

Two sub-cases observed in the Sep 1 21:06 CT run:

1. **Fabricated diagnostic counts**: Script printed "Leads created in last hour: 56" but `lead_scraper.oliabo_leads` shows 0 new rows in the last 24 hours (latest: 2026-08-30 08:08). The engine's `check_oliabo_scrapers()` diagnostic function is itself an untrusted metric — it queries stale or wrong tables.

2. **False-negative restart**: Script printed "No msv_lookup process found — may need to start fresh" but `pgrep -af 'msv_scraper|verified_msv|thatsthem'` shows 16+ running processes. The restart function's pgrep fallback failed despite matching patterns, or systemctl restart failed silently.

**Cause**: 
- Diagnostic functions query the same unreliable sources as metric alerts (stale tables, wrong DBs, legacy connections)
- Restart functions may use wrong process-name patterns, wrong systemd unit names, or fail silently without propagating the error

**Detection**: When the reaction engine prints any diagnostic number or action result, verify it independently:

```sql
-- Verify claimed lead count
SELECT count(*) FROM lead_scraper.oliabo_leads WHERE created_at > NOW() - INTERVAL '1 hour';

-- Verify claimed process absence
pgrep -af 'msv_scraper|verified_msv|thatsthem';
```

**Rule**: The reaction engine's stdout is a hypothesis, not ground truth. Apply the same verification workflow to its diagnostic output as you would to any metric alert.

**Pitfall**: Fabricated "56 leads" creates false confidence that scrapers are healthy, suppressing legitimate escalation. False-negative "no process found" wastes cycles investigating phantom failures. Both are noise that reduce signal-to-noise ratio of the entire reaction system.

**Fix direction** (for `production_reactions.py`):
1. Make diagnostic functions query the same ground-truth tables as this skill's verification workflow
2. Make restart functions return explicit success/failure with the actual error message, not generic "may need to start fresh"
3. After every restart attempt, verify with `pgrep` or `systemctl status` before reporting success

**Additional missing-handler case (Sep 1 2026)**: `vera_enricher.vera_throughput = 0` has no reaction defined in `production_reactions.py`. The engine prints "No reaction defined for vera_enricher.vera_throughput" and skips the alert entirely. This is the same class of bug as Pattern 23 (missing `email_engagement_hour` handler). Every metric that can fire in `production_alerts` MUST have a reaction entry.

### Pattern 28: Pre-Run Collection Timing Artifact Fires False Alerts (Sep 1 2026, 22:05 CT)

**Symptom**: A pre-run or auxiliary collection script fires `oliabo_leads.leads_produced_hour = 0` and `leads_with_email_hour = 0` as critical alerts. The main hourly `production_tracker.py` run 3 minutes later does NOT re-fire these alerts because it reads the correct active feed (`ecosystem_central.lead_scraper.oliabo_leads`) and gets 56 leads/hr with 2 emails/hr.

**Cause**: The pre-run collection either:
1. Queried a different/wrong database/table than the main tracker
2. Ran during a brief write latency window where recent rows hadn't committed yet
3. Used a stale connection or cached plan that missed the latest inserts

**Detection**:
```sql
-- Run this immediately after a false-positive alert to confirm the data exists
SELECT count(*) FROM lead_scraper.oliabo_leads
WHERE created_at > NOW() - INTERVAL '1 hour';
-- If > 0: the alert was a timing artifact, not a real failure

-- Check if the main tracker already corrected itself
SELECT pipeline_name, metric_name, current_value, triggered_at
FROM production_alerts
WHERE pipeline_name = 'oliabo_leads'
  AND triggered_at > NOW() - INTERVAL '10 minutes';
-- If main run didn't re-fire: pre-run was wrong
```

**Fix direction**:
1. **Never react to pre-run alerts in isolation**. Always run the main `production_tracker.py` first and verify its output matches ground truth before taking any fix action.
2. **Resolve stale pre-run alerts** that the main run didn't reproduce — they are noise.
3. **Investigate the pre-run script's data source** — if it's querying a different DB/table than the main tracker, that's the bug to fix, not the worker.

**Rule**: The main hourly tracker is the source of truth. Pre-run/auxiliary collections are diagnostic only. If they disagree with the main run, the pre-run is wrong ~90% of the time.

**Pitfall**: Running `production_reactions.py` immediately after a pre-run alert spike will restart workers for a problem that doesn't exist. Always verify with the main tracker's most recent collection before reacting.

### Pattern 22: `production_tracker.py` Defensive NULL Check — `if row:` vs `if row is not None:` (Sep 1 2026)

**Symptom**: `msv_lookup_throughput = 0.0` (critical) while `pipeline_metrics` shows recent entries with `metric_value = 516`. The metric is reading stale data despite the fallback query being present in the code.

**Cause**: In `production_tracker.py` `collect_msv_pipeline()`, the first query uses `measured_at >= NOW() - INTERVAL '1 hour'`. When the tracker runs late or `pipeline_metrics` writes are delayed, this window misses the most recent entry. The fallback query exists but uses `if row:` — while this technically works for tuples (tuples are truthy even if first element is 0), the pattern is fragile. A future refactor changing the query to return a scalar or a custom type could make `if row:` behave unexpectedly. The defensive `if row is not None:` makes intent explicit and survives query-shape changes.

**Fix** (in `production_tracker.py`):
```python
# Before:
if row:
    msv_throughput = row[0]

# After:
if row is not None:
    msv_throughput = row[0]
```

**Verification** (ad-hoc test, passed Sep 1 2026):
```python
# Simulate fetchone returning (0, datetime) — falsy metric but truthy tuple
mock_ch.fetchone.side_effect = [(0, '2026-09-01 17:00:00')]
results, _ = pt.collect_msv_pipeline(mock_conn)
assert results[0][1] == 0  # PASS — value used, not skipped

# Simulate first query returning None, fallback returning valid row
mock_ch.fetchone.side_effect = [None, (516, '2026-09-01 17:05:10')]
results, _ = pt.collect_msv_pipeline(mock_conn)
assert results[0][1] == 516  # PASS — fallback used
```

**Pitfall — `pipeline_metrics` timing gap causes false-low alerts**: `pipeline_metrics` writes happen ~hourly by external scripts. A 1-hour window in `collect_msv_pipeline()` can miss the most recent entry, causing the fallback to fire. The fallback returns the most recent value (correct), but if the fallback itself is broken or missing, the metric reports 0. Always check `pipeline_metrics.measured_at` freshness before trusting `msv_lookup_throughput`.

**Pitfall — `leads_with_email_hour` tracks wrong table**: The reaction script's `check_email_pipeline()` queries `lead_scraper.email_events` (which does not exist in `leads_db`). The actual email enrichment writes to `people_unified.people.emails` (source='msv') via holehe, and `lead_scraper.oliabo_leads.email` via the Oliabo feed. A metric alert on `leads_with_email_hour = 0` while `people.emails` shows 311/hr in the last hour is a table-mismatch false positive, not a pipeline failure.

### Pattern 31: SOCKS5 Proxy Failure as MSV Throughput Root Cause (Sep 2 2026)

**Symptom**: `msv_lookup_throughput` drops to 333–653/hr (target 2708). Workers show 0% CPU, stuck in error loops. Logs show `ERR_PROXY_CONNECTION_FAILED` or `server closed the connection unexpectedly` against target sites (e.g. menstoppingviolence.org).

**Root cause (verified)**: The SOCKS5 proxy (e.g. `100.118.196.66:1080`) is **completely down**. curl test returns `000` or `PROXY FAIL`. All workers alive but every navigation fails at the proxy layer.

**Detection**:
```bash
# Quick proxy health check
curl -s -o /dev/null -w "%{http_code}" --proxy socks5://100.118.196.66:1080 https://www.menstoppingviolence.org
# 000 = proxy dead, not a site issue

# Confirm workers are alive but stuck
ps aux | grep 'msv_scraper\|verified_msv' | grep -v grep | wc -l
# Should show 20+ if workers are healthy
```

**Fix direction**:
1. Restart the proxy service (SOCKS5/Tor/Privoxy) on the proxy host
2. Or point scrapers to an alternate proxy
3. Or run scrapers without proxy if the target site doesn't require it

**Anti-pattern — restarting workers**: Workers are healthy; restarting them changes nothing and may cause brief output drops. Fix the proxy or network path, not the scraper fleet.

**Distinction from external throttling**: Cloudflare/thatsthem throttling shows partial success (some pages load, some get 403/429). Proxy failure shows 100% connection failure on every request. Both produce low throughput, but the fix is different.

### Pattern 32: Empty Database Masquerading as Broken Pipeline (Sep 2 2026)

**Symptom**: Metric queries return `relation "X" does not exist` or `0` rows for tables that "should" have millions of rows. Pre-run scripts report phantom alerts against non-existent tables.

**Root cause**: The database being queried is a **shell** — it contains only test tables (`test_emails`, `test_people`) or is completely empty. Real production data lives in a different database entirely.

**Detection**:
```sql
-- Step 1: List ALL databases
SELECT datname FROM pg_database ORDER BY datname;

-- Step 2: List tables in the suspect DB
SELECT schemaname, tablename FROM pg_tables WHERE schemaname NOT IN ('pg_catalog','information_schema');

-- Step 3: If only test_emails/test_people appear, this DB is a shell
-- Find the real DB by searching for the table across ALL candidate databases
```

**Real-world example (Sep 2 2026)**:
- `leads_db`: contains only `test_emails`, `test_people` — zero real lead data
- `ecosystem_central.lead_scraper.oliabo_leads`: 1,049,541 rows, actively written to
- Pre-run script queried `leads_db.lead_scraper.oliabo_leads` → `relation does not exist`
- `lead_scraper` is a **schema** in `ecosystem_central`, not a database

**Fix**: Always run the 3-step pre-flight (`\l` → `\dt` → `\d`) before trusting any metric source. Never assume a database name from memory or script defaults.

### Pattern 33: Schema-vs-Database Name Confusion (Sep 2 2026)

**Symptom**: Script references `lead_scraper.oliabo_leads` and gets `relation "lead_scraper" does not exist` or `relation "oliabo_leads" does not exist`.

**Root cause**: `lead_scraper` is a **schema** within `ecosystem_central`, not a standalone database. The correct reference is `ecosystem_central.lead_scraper.oliabo_leads` (database.schema.table).

**Detection**:
```sql
-- Confirm schemas in the current database
SELECT nspname FROM pg_namespace WHERE nspname NOT LIKE 'pg_%' ORDER BY nspname;

-- Confirm lead_scraper is a schema, not a database
SELECT datname FROM pg_database WHERE datname = 'lead_scraper';
-- Returns 0 rows = not a database

-- Correct query
SELECT count(*) FROM lead_scraper.oliabo_leads WHERE created_at > now() - interval '1 hour';
-- Works when connected to ecosystem_central
```

**Pitfall**: Scripts that say `conn_lead.cursor()` and query `FROM oliabo_leads` may be connecting to the wrong database entirely. Always verify the connection target before trusting the query result.

### Pattern 30: Vera Daily/Hourly Data Discrepancy — Trust the Source, Not the Rollup (Sep 2 2026)

**Symptom**: `production_daily.vera_throughput = 80,658` for a given day, but every `production_hourly` bucket for that same day shows `vera_throughput = 0`.

**Cause**: The daily rollup (`production_daily`) may be populated from a different source than the hourly collector (`production_hourly`), or the daily value may be stale/manual. This is not a metric query bug — it's a **data provenance mismatch** between two aggregation layers.

**Detection**:
```sql
-- Hourly source (what the collector writes)
SELECT hour_bucket, metric_value
FROM production_hourly
WHERE pipeline_name = 'vera_enricher'
  AND metric_name = 'vera_throughput'
  AND hour_bucket >= CURRENT_DATE - INTERVAL '1 day'
ORDER BY hour_bucket;

-- Daily rollup (what the report shows)
SELECT report_date, daily_total, attainment_pct
FROM production_daily
WHERE pipeline_name = 'vera_enricher'
  AND metric_name = 'vera_throughput'
  AND report_date = CURRENT_DATE - INTERVAL '1 day';

-- If daily_total > 0 but ALL hourly buckets = 0: provenance mismatch confirmed.
```

**Fix direction**:
1. Identify the true source of the daily total — is it from `pipeline_metrics`, a worker log, or a manual entry?
2. If the daily total is stale/manual: delete or correct it, then re-run the daily rollup from the hourly source
3. If the hourly collector is under-reporting: fix the collector's source query
4. Until resolved: **do not use daily totals for vera_enricher as ground truth**. Query `production_hourly` or the worker's actual output table instead.

**Rule**: When a daily rollup contradicts every hourly bucket that feeds it, the rollup is wrong ~90% of the time. Hourly buckets are individually written by the collector; the daily total is a derived artifact that can inherit stale data from prior runs.

### Pattern 29: Daily-Paced Metrics Fire False Overnight Alerts (Sep 2 2026)

**Symptom**: A metric with a daily target fires critical alerts overnight because its hourly rate is 0, even though the daily pace is achievable. Examples:
- `oliabo_signups.personal_signups_hourly = 0` (target ≈0.042/hr = 1/day) at 01:00
- `email_engagement.emails_sent_hour = 0` (target 100/hr) at 01:00–07:00
- `email_engagement.email_engagement_hour = 0` (target 5/hr) at 01:00–07:00

**Cause**: The metric is reported hourly but paced to a daily or business-hours target. During natural inactivity windows (overnight, early morning), the hourly value is legitimately 0. The alert logic treats any sub-threshold hourly rate as a failure, producing noise that obscures real daytime problems.

**Detection**:
```sql
-- Check whether the metric has ANY recent activity in a wider window
SELECT count(*) FROM oliabo_pipelines
WHERE sponsor_account_id IS NULL
  AND enrolled_by_user_id = 2
  AND enrolled_at > NOW() - INTERVAL '8 hours';
-- If 0 at 01:00 but >0 by 10:00: overnight suppression needed

-- Check whether the metric's "daily target / 24" is an unrealistic hourly floor
SELECT target_hourly, target_daily, round(target_daily::numeric/24, 4) AS implied_hourly
FROM production_targets
WHERE pipeline_name = 'oliabo_signups' AND metric_name = 'personal_signups_hourly';
-- If target_hourly ≈ 0.042 but actual activity is daytime-concentrated: suppress overnight
```

**Fix** (in `production_tracker.py` alerting logic):
```python
if is_rate or "hour" in metric_name:
    local_hour = datetime.now().hour
    suppressed = False

    # Daily-paced signups: only realistic during waking hours
    if pipeline_name == "oliabo_signups" and metric_name == "personal_signups_hourly":
        if local_hour < 8 or local_hour >= 23:
            suppressed = True

    # Email outreach: daytime-paced, low activity 01:00–07:00
    if pipeline_name == "email_engagement" and metric_name in ("emails_sent_hour", "email_engagement_hour"):
        if local_hour >= 1 and local_hour < 7:
            suppressed = True

    if not suppressed:
        # existing threshold comparison...
```

**Rule**: When a metric's effective hourly target is derived from a daily goal (`daily_target / 24`), assume it is **not uniformly distributed** across all 24 hours. Suppress alerts during windows where 0 activity is the expected baseline. The suppression window should be derived from the metric's actual activity pattern, not from the target math.

**When NOT to suppress**: Metrics that should run 24/7 (MSV lookup throughput, Vera throughput when backlog > 0, revenue) have no safe overnight window. Keep them alerting around the clock.

**Verification** (ad-hoc test, passed Sep 2 2026):
```python
# Test suppressed overnight
assert not alerts_fired_for("oliabo_signups", "personal_signups_hourly", hour=1)
assert not alerts_fired_for("email_engagement", "emails_sent_hour", hour=3)

# Test still fires during daytime
assert alerts_fired_for("oliabo_signups", "personal_signups_hourly", hour=10)
assert alerts_fired_for("email_engagement", "emails_sent_hour", hour=10)
```

**Pitfall — suppressing the wrong metric**: Don't suppress `leads_produced_hour` overnight. Lead scrapers run 24/7 and should produce leads during all hours. Only suppress metrics where the underlying business process is inherently daytime-only (signup enrollment, outreach sends).

**Pitfall — suppressing idle workers as if they were overnight metrics**: `vera_throughput = 0` overnight is only legitimate if `vera_backlog = 0`. If backlog > 0, the worker is broken regardless of hour. See Pattern 3 (Queue Drained = Zero Throughput) for the backlog-check pattern.

### Pattern 34: Dry-Run Returns "No Active Alerts" but DB Confirms Persistent Problems (Sep 19 2026)

**Symptom**: `production_reactions.py --dry-run` returns "No active alerts to react to." But `production_hourly` shows all critical metrics still far below target. The engine did nothing.

**Cause**: The engine's `get_active_alerts()` filter is `WHERE resolved = false AND acknowledged = false`. All alerts have `acknowledged=true` (marked by earlier reaction cycles or manual acknowledgment), so they vanish from the engine's view. But `resolved=false` — the problems are NOT fixed.

**This is NOT a "everything is fine" state.** It means "the engine is not acting on anything new right now."

**Execution sequence when dry-run returns nothing but problems persist:**

1. **Verify problems still exist** — Query `production_hourly` for the most recent hour bucket. Confirm metrics are still below target.
2. **Check escalation cooldowns** — Query `successbrian_outbox` for last outbox entry per (pipeline, metric). If within 6h window, do NOT escalate — the engine's `should_escalate_to_brian` handles it when the engine runs.
3. **Manually execute --fix-* functions** for each confirmed problem:
   - `--fix-revenue`: runs `check_revenue_pipeline()` (diagnostic)
   - `--fix-oliabo`: runs `check_oliabo_scrapers()` (diagnostic)
   - `--fix-vera`: runs `restart_vera_worker()` (process HUP)
   - `--fix-holehe`: runs `restart_holehe()` (process restart)
4. **Report deltas**: fixes executed, verified problems, Brian decisions needed. Do NOT re-report known persistent problems as new.

**Sep 19 2026 findings**: velocity_events confirmed dead (0 events in 7d, fixture since July 11). Email: 303/hr added, 0/hr sent (outreach_sender.py not running). Vera: 2 workers running (HUP'd). Oliabo: steady 12/hr vs 45 target. Cooldowns active (last outbox 10:28 CDT).

**Key rule**: When dry-run finds nothing but DB confirms problems, manually execute the script's own diagnostic/fix functions for each confirmed issue. Never escalate if cooldown active. Never report persistent problems as new.

## Recovery Workflows

### MSV Scraper Recovery

When MSV throughput drops below target:

1. **Check for idle scrapers**: `ps auxf | grep msv_scraper` — look for 0% CPU, 0-byte logs, elapsed > 24h
2. **Kill stuck workers**: `kill -9 <pid>` for confirmed idle processes
3. **Reset stale claims**: Update `status='claimed'` back to `pending` if `claimed_at` > 4h old
4. **Verify write targets**: Check `people.emails`/`people.phones` insert rate, not legacy `msv_results`
5. **Restart batch**: `bash /home/people_enricher/start_msv_all.sh`

**Verification**: `SELECT count(*) FROM people.emails WHERE created_at > now() - interval '1 hour'` should show 500+ inserts/hr.

### Enrichment Worker Schema Drift

**Symptom**: `enrichment_cycle.py` crashes with `column "title" does not exist`.

**Fix Pattern**:
1. Read actual schema: `\d enriched_leads` or `information_schema.columns`
2. Rewrite query to match actual columns
3. Fix NULL crashes: `(lead.get('name') or '?')[:60]` instead of `lead['name'][:60]`
4. Verify with test run before scheduling

### Pattern 8: Naive Timestamp vs `NOW()` Comparison (Aug 31 2026)

**Symptom**: `production_tracker.py` reports `leads_produced_hour = 0` AND `leads_with_email_hour = 0`, but a manual `SELECT count(*) FROM oliabo_leads WHERE created_at > now() - interval '1 hour'` returns 232. Same source table, same DB, same hour window — opposite answers.

**Cause**: `lead_scraper.oliabo_leads.created_at` is `timestamp WITHOUT time zone` (naive). The script compares with `NOW() - INTERVAL '1 hour'`, which returns `timestamptz`. Postgres compares by implicitly casting the naive value to UTC, which is fine logically but **the server's timezone is set to `America/Chicago` (UTC-05/-06)** — so naive `created_at` values are actually stored in *server local time* without any offset marker. The cast then interprets them as UTC, shifting them by 5–6 hours. The "last 1 hour" predicate effectively asks for naive rows where `(created_at_utc + 5h) > (now_utc - 1h)`, which silently excludes most of the "real" recent rows.

Same bug fires `leads_with_email_hour = 0` despite 8,636 leads_with_email in 24h.

**Detection**:
```sql
-- Confirm the column type (this is the smoking gun)
SELECT column_name, data_type, datetime_precision
FROM information_schema.columns
WHERE table_schema='public' AND table_name='oliabo_leads' AND column_name='created_at';
-- data_type should be 'timestamp without time zone' (BAD) vs 'timestamp with time zone' (GOOD)

-- Compare NOW() vs latest row directly
SELECT now() AS server_now, created_at AS latest, (now() - created_at) AS age
FROM oliabo_leads ORDER BY created_at DESC LIMIT 1;
-- If server_now - latest shows ~5-6h when wall-clock age is "a few minutes",
-- the column is naive and server TZ is non-UTC.

-- Try all three query forms:
SELECT count(*) FROM oliabo_leads WHERE created_at > NOW() - INTERVAL '1 hour';           -- script's version, returns 0
SELECT count(*) FROM oliabo_leads WHERE created_at > now() - interval '1 hour';         -- lowercase, same bug
SELECT count(*) FROM oliabo_leads WHERE created_at AT TIME ZONE 'UTC' > NOW() - INTERVAL '1 hour';  -- explicit cast, returns 232
```

**Fix** (in `production_tracker.py`, not the DB):
```python
# In collect_oliabo_leads(), cast both sides:
ch.execute("""
    SELECT count(*) FROM oliabo_leads
    WHERE created_at AT TIME ZONE 'UTC' > NOW() - INTERVAL '1 hour'
""")
# Apply the same fix to leads_with_email_hour, leads_produced_day, leads_total.
```

Long-term: `ALTER TABLE lead_scraper.oliabo_leads ALTER COLUMN created_at TYPE timestamptz USING created_at AT TIME ZONE 'UTC';` — one DDL, fixes every comparison forever.

### Pattern 9: Legacy `velocity_events` Fixture Masking Live Revenue (Aug 31 2026)

**Symptom**: `revenue.revenue_hour = 0`, `revenue_day = 0`, `revenue_total = $14067` (from July test events). Script exits clean. Dashboard shows "revenue down". But `flip_sales`, `sales_orders` (status='paid'), and `content_revenue` are all written to by live transactions.

**Cause**: `collect_revenue()` queries `public.velocity_events.revenue_usd` first. That table was manually populated in July 2026 as a test fixture (rows like `CONV-001` `AI Mastery Course` $47.50, `CONV-002` `Course Creator Pro` $120.00, `CONV-003` `AI Mastery Course` $47.50). 25 rows total, all from `meghan-assist-1` test runs. `max(timestamp)` = July 11, `max(created_at)` = July 19. No live revenue has ever written to it.

Live revenue (real flips, real sales orders, real affiliate commissions) lands in `flip_sales.sale_price`, `sales_orders.total`, `content_revenue.amount` — none of which the script sums.

**Detection** (cheaper than rebuilding the script):
```sql
-- Is velocity_events actually live?
SELECT max(timestamp), max(created_at), count(*) FROM velocity_events;
-- max(timestamp) older than a few days = fixture, not live

-- What's actually moving money right now?
SELECT 'flip_sales' src, count(*), sum(sale_price) FROM flip_sales WHERE sold_at > now() - interval '24 hour'
UNION ALL
SELECT 'sales_orders paid', count(*), sum(total) FROM sales_orders
  WHERE created_at > now() - interval '24 hour' AND payment_status ILIKE '%paid%'
UNION ALL
SELECT 'content_revenue', count(*), sum(amount) FROM content_revenue
  WHERE received_at > now() - interval '24 hour';
```

**Fix**: extend `collect_revenue()` to UNION ALL across `flip_sales` + `sales_orders` (paid) + `content_revenue`. Don't "patch" velocity_events — it's permanently stale by design (test fixture). Add a sanity check: if `velocity_events.max(timestamp) < now() - interval '30 days'` and `max(created_at) < now() - interval '30 days'`, log a WARNING and skip that source.

**Reference for full triage** (Aug 31 18:00 cron): 6 alerts fired, 4 were false positives (Patterns 8 + 9 fired twice each — 2 oliabo metrics + 4 revenue metrics). 2 were real: `msv_lookup_throughput` (530 vs target 2708, real underperformance) and `vera_enricher.vera_throughput` (0, DeepSeek balance kill-switch — see MEMORY: needs manual top-up at platform.deepseek.com).

## Quick Reference: Tables to Trust

| Pipeline | Metric Table (often stale) | Actual Table (ground truth) | Watch for |
|----------|---------------------------|----------------------------|-----------|
| Oliabo leads | production_hourly.leads_produced_hour | lead_scraper.oliabo_leads.created_at | **Pattern 8**: column is `timestamp` (naive), server TZ ≠ UTC |
| MSV lookup | public.msv_results | people.emails.created_at | Pattern 2: legacy table no longer written to |
| Vera enrichment | production_hourly.vera_throughput | people.tasks (task_type='vera_enrich') | Pattern 3: queue drained, not worker dead |
| Oliabo signups | production_hourly.personal_signups_daily + personal_signups_monthly | lead_scraper.oliabo_pipelines or `public.v_oliabo_all_signups.enrolled_at` | `personal_signups_hourly` REMOVED Sep 2 — always fired; daily/monthly only. See Pattern 29 for overnight suppression |
| Revenue | production_hourly.revenue_hour | flip_sales.sale_price + sales_orders.total + content_revenue.amount | **Pattern 9**: velocity_events is a fixture, not live |
| Vera throughput | pipeline_metrics.vera_enricher.throughput | pipeline_metrics.vera_enricher.throughput (same table — actually OK) | If 0, check DeepSeek balance kill-switch first |
| Oliabo emails | production_hourly.leads_with_email_hour | lead_scraper.oliabo_leads.email + people_unified.people.emails | **Pattern 21**: enrollment gap, not lead gap |
| **Reaction engine diagnostics** | **script stdout** | **same ground-truth queries as above** | **Pattern 27**: diagnostic output itself can be fabricated |
| **Vera daily totals** | **production_daily.vera_throughput** | **production_hourly.vera_throughput** | **Pattern 30**: daily rollup may not match hourly source — verify provenance before trusting |

## Verification Order (when an alert fires)

1. **Read the script** to find the exact source table + WHERE clause (don't guess).
2. **Inspect the column type** (timestamptz vs timestamp, the unit, the timezone).
3. **Run the EXACT query the script runs** against the source DB with the script's user/role.
4. **Run an independent ground-truth query** (e.g. cast to timestamptz, or count from a different column).
5. **If they disagree**: the script is wrong. Patch the script, not the data.
6. **If they agree and both show the failure**: the failure is real. Escalate.

## Alert Deduplication Verification

Before escalating a new alert, verify it's not a repeat of an existing unacknowledged alert. This prevents alert fatigue and false-positive noise.

### Production Tracker Alert Deduplication

There are TWO dedup checks — one inside the script (insertion), one outside (reporting). They use DIFFERENT criteria and can diverge.

#### Script Internal Dedup (insertion into production_alerts)

Prevents creating duplicate alert rows. Checks for existing unacknowledged AND unresolved rows:
```sql
WHERE pipeline_name = %s AND metric_name = %s AND acknowledged = false AND resolved = false
```
If found → no INSERT. If NOT found → INSERT a new row (even if an unacknowledged row exists that is already resolved=true).

**This means**: the script will ALWAYS create new alert rows when all existing unacknowledged rows are resolved=true. This happened on Sep 19 2026 — all 8 unacknowledged rows were resolved=true, so the script fired 6 new alerts (4 critical + 2 warning) that it considered "new inserts."

#### User Reporting Rule (what to report to Brian)

Only report critical alerts that lack ANY unacknowledged row — regardless of resolved status:
```sql
SELECT pipeline_name, metric_name FROM production_alerts
WHERE acknowledged = false AND pipeline_name IN (...)
```
A metric is a REPEAT if there exists ANY row with `acknowledged = false` for that (pipeline, metric) — even if `resolved = true`. A metric is NEW only if NO unacknowledged row exists at all.

**Sep 19 2026 example**: Script fired 4 critical alerts:
- `revenue.revenue_hour` → NO unacknowledged row exists → **NEW**
- `vera_enricher.vera_throughput` → 2 unacknowledged rows exist (resolved=true) → **REPEAT**
- `email_engagement.email_engagement_hour` → 1 unacknowledged row exists (resolved=true) → **REPEAT**
- `email_engagement.emails_sent_hour` → NO unacknowledged row exists → **NEW**

Key insight: when `resolved=true` unacknowledged rows exist, the script creates NEW DB rows but the user should NOT report them as new. The gap between these two checks is the source of false escalations.

#### Universal Rule

Before escalating, verify against `production_alerts` for ANY unacknowledged row (`acknowledged = false`) for the same (pipeline, metric), regardless of `resolved` status. If found → repeat. If none → new. If all are repeats → `[SILENT]`.

See `references/sep19-production-tracker-dedup.md` for the Sep 19 2026 session analysis.

### Production Tracker Verification Gate (Session Example, Sep 2026)

When the production tracker collects hourly metrics and fires critical alerts, the following verification gate determines whether each alert is genuine or a repeat of an existing unacknowledged issue:

**Step 1 — Run production tracker** and collect fired critical alerts.

**Step 2 — For each fired alert (pipeline, metric), verify against `production_alerts`:**

```sql
SELECT pipeline_name, metric_name, current_value, threshold_value, severity, acknowledged, resolved
FROM production_alerts
WHERE acknowledged = false AND resolved = false
  AND (pipeline_name, metric_name) IN (
    ('revenue', 'revenue_hour'),
    ('vera_enricher', 'vera_throughput'),
    ('email_engagement', 'email_engagement_hour')
  )
ORDER BY triggered_at DESC;
```

**Step 3 — Compare**: If the (pipeline, metric) combination already has an unacknowledged row (`acknowledged = false AND resolved = false`), the new alert is a repeat. No escalation needed.

**Step 4 — If ALL fired alerts have existing unacknowledged rows**, respond `[SILENT]` — no new escalations.

**Step 5 — If any fired alert does NOT have an existing unacknowledged row**, proceed with normal escalation workflow (reaction engine, outbox, etc.).

**Session example (Sep 8 2026)**: The tracker fired 3 critical alerts (`revenue.revenue_hour: 0.0`, `vera_enricher.vera_throughput: 0.0`, `email_engagement.email_engagement_hour: 0.0`). All 3 already existed as unacknowledged rows in `production_alerts` (created minutes earlier at 00:48:58). Result: `[SILENT]` — no new escalations.

**Anti-pattern to avoid**: Reporting alerts without first checking `production_alerts` for existing unacknowledged rows. This creates alert fatigue and redundant escalations to Brian. The production tracker's dedup gate is the first line of defense; the reaction engine's dedup (ack-then-recur pattern) is the second.

### Verification Workflow for Alert Deduplication

To verify if an alert is truly new (requiring escalation) vs a repeat of an existing unacknowledged alert:

1. Check for existing unacknowledged alerts:
   ```sql
   SELECT pipeline_name, metric_name, current_value, threshold_value, severity, acknowledged, resolved, triggered_at
   FROM production_alerts
   WHERE acknowledged = false AND resolved = false
   ORDER BY triggered_at DESC;
   ```
2. Compare the newly triggered alert against this list
3. Only escalate if the alert is NOT already represented by an existing unacknowledged production_alerts row for the same (pipeline, metric)
4. If everything is a repeat/known alert or nothing new, respond with exactly `[SILENT]` (nothing else)

### Production Alerts Table Schema (ecosystem_central.public.production_alerts)

| Column | Type | Purpose |
|--------|------|---------|
| `id` | BIGSERIAL PK | Unique alert row |
| `pipeline_name` | TEXT | e.g. `oliabo_leads`, `revenue` |
| `metric_name` | TEXT | e.g. `leads_with_email_hour` |
| `current_value` | REAL | Metric value when alert fired |
| `threshold_value` | REAL | Target/threshold that was crossed |
| `direction` | TEXT | `'below'` (alert fires when below target) |
| `severity` | TEXT | `'warning'` or `'critical'` |
| `message` | TEXT | Human-readable alert message |
| `suggested_action` | TEXT | From the reaction engine's action table |
| `goal_id` | INT | Links to SBOS goal hierarchy |
| `triggered_at` | TIMESTAMPTZ | When the alert row was created |
| `acknowledged` | BOOLEAN | Mark read; doesn't suppress re-fire next cycle |
| `acknowledged_at` | TIMESTAMPTZ | When acknowledged |
| `resolved` | BOOLEAN | Permanently closed; stops future alerts for this pair |
| `resolved_at` | TIMESTAMPTZ | When resolved |

### The "Ack-Then-Recur" Pattern

When a metric stays below target across multiple hourly runs, the alert cycle looks like:

1. **Cycle 1** (e.g. 17:06): `production_tracker.py` fires alert → checks `production_alerts` for existing `acknowledged=false AND resolved=false` row for same (pipeline, metric) → finds none → **new row created** (id=N, ack=false, resolved=false)
2. **Reaction engine or Brian acknowledges** at ~17:30: row updated to `acknowledged=true, acknowledged_at=NOW()`, but `resolved` stays `false`
3. **Cycle 2** (e.g. 17:45): script checks for existing unacked+unresolved row → finds NONE (old row is now `acknowledged=true`) → **new row created** (id=N+1, ack=false, resolved=false)

Result: the same metric gets fresh alert IDs each cycle as long as someone keeps acknowledging without resolving. The dedup only suppresses within the same `acknowledged=false AND resolved=false` state.

**Diagnostic query** to see the full lifecycle for a specific pair:
```sql
SELECT id, pipeline_name, metric_name, current_value, threshold_value,
       severity, triggered_at, acknowledged, acknowledged_at,
       resolved, resolved_at
FROM production_alerts
WHERE pipeline_name = %s AND metric_name = %s
ORDER BY triggered_at DESC LIMIT 15;
```
A sequence of ack'd rows with new `triggered_at` timestamps every ~1h = persistent issue, not a fluke. Only the most recent unacked+unresolved row matters for dedup.

**Exact dedup code in production_tracker.py** (lines 654-658):
```python
ch.execute("""
    SELECT message, suggested_action FROM production_alerts
    WHERE pipeline_name = %s AND metric_name = %s AND acknowledged = false
    AND resolved = false ORDER BY triggered_at DESC LIMIT 1
""", (pipeline_name, metric_name))
existing = ch.fetchone()
if not existing:
    # INSERT new alert row
```

This complements the verification workflow by preventing alert noise at the detection stage, while the main verification workflow handles validation of real issues.

This order has held across Aug 30 + Aug 31 sessions: every false-positive we escalated had a script bug, never a data bug.

## References

- `references/sep01-frozen-pipeline-max-updated-at.md` — Sep 1 31-day frozen deal_pipeline diagnosis: `MAX(updated_at)` smoking gun, misleading diagnostic counts, anti-pattern of restarting workers
- `references/sep01-consolidated-escalation-pattern.md` — When ≥3 alerts fire from one root cause, write ONE consolidated priority-1 outbox message describing the meta-pattern instead of N duplicate per-alert escalations
- `references/aug31-six-alert-triage.md` — Full session report with 6 alerts, 4 false positives, DB verification queries, and fixes applied
- `references/aug31-reaction-engine-escalation-loop.md` — `escalate_to_brian()` broken-loop diagnosis: stacked `ESCALATED:` clones, no outbox write, root pipeline state
- `references/aug31-naive-timestamp-bug.md` — production_tracker.py naive-timestamp comparison bug (Pattern 8) with cast fix
- `references/sep01-oliabo-source-fix.md` — Oliabo lead source confusion: wrong DB causes false-zero alerts (Pattern 14) with verification recipe and bytecode-cache pitfall
- `references/sep01-ack-backlog-filter-mask.md` — production_reactions.py `--alerts` filter masks 86 acknowledged-unresolved alerts (Pattern 11) with filter + upsert fixes
- `references/sep01-1400-run-email-bug-and-stale-writers.md` — Sep 1 14:00 run: email metrics tuple-indexing bug (Pattern 15), pipeline_metrics stale writer (Pattern 16), stale alert accumulation, revenue dead since July 11
- `references/sep01-1615-run-msv-task-type-fragmentation.md` — Sep 1 16:15 run: MSV throughput false restart recommendation (workers alive but throttled), Vera healthy idle, enrollment gap vs lead gap, revenue frozen pipeline, Pattern 18 task-type fragmentation
- `references/sep01-msv-profile-stall-enrollment-gap.md` — Sep 1 18:15 run: MSV verified_profile_map write stall (13 days, Cloudflare), oliabo enrollment gap with 5,410 contactable leads, production_tracker.py defensive NULL check fix, ad-hoc verification results
- `references/aug31-velocity-events-fixture.md` — velocity_events as test fixture masking live revenue (Pattern 9) with multi-table UNION fix
- `references/sep01-1830-run-reaction-findings.md` — Sep 1 18:30 CT run: 20-alert reaction engine execution, vera service name mismatch (Pattern 24), missing email_engagement_hour handler (Pattern 23), escalation dedup suppression (Pattern 25), msv-enrich-tracker.service dead (Pattern 26)
- `references/sep01-2106-run-reaction-diagnostic-fabrication.md` — Sep 1 21:06 CT run: reaction engine diagnostic output fabricated (Pattern 27), false-negative MSV restart, vera_throughput missing handler, oliabo scraper genuinely dead
- `references/sep02-0300-run-silent-after-escalation.md` — Sep 2 03:00 CT run: [SILENT] response when outbox showed recent identical escalation; decision rule for when silence is correct vs when to re-escalate
- `references/sep04-hourly-collection-run.md` — Sep 4 17:45 CT run: ack-then-recur pattern, 4 NEW vs 1 repeat critical alerts, production_alerts table schema, vera throughput value drift (28→0)
- `references/sep18-hourly-collection-run.md` — Sep 18 07:23 CT run: 6 alerts fired, dedup gate found 3 NEW critical (vera_throughput, email_engagement_hour, emails_sent_hour) vs 1 repeat (revenue_hour); `personal_signups_hourly` removed from tracker
- `references/sep18-evening-silent-pass.md` — Sep 18 21:08 CT run: 7 alerts fired, ALL repeats of existing unacknowledged rows → [SILENT]. Documents the dedup gate working correctly when all alerts share the same unacked+unresolved state.
- `references/verify-alerts-ad-hoc-pattern.md` — Ad-hoc verification script pattern: temporary sqlite3-backed behavioral validation, verify_alerts.py read-only alert inspection, production_reactions.py live-run side effects (alert acknowledgment clears active state)
- `references/sep19-production-tracker-dedup.md` — Sep 19 dedup criterion divergence: tracker's internal dedup (acknowledged=false AND resolved=false) vs user-level reporting rule (acknowledged=false only); both checks agree on [SILENT] when all alerts map to existing unacknowledged+unresolved rows
- `references/sep19-reactions-no-active-alerts.md` — Sep 19 execution sequence: when dry-run returns "No active alerts" but DB confirms persistent problems, manually execute --fix-* diagnostics, verify cooldowns via outbox, execute auto-fixes, report deltas
