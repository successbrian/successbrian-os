---
name: production-alert-diagnostics
title: Production Alert Diagnostic Patterns
description: Diagnose silent monitoring gaps despite clean dry-run.
version: 1.0.0
author: Altair
license: MIT
---

> **⚠ SONIC-ONLY — DeepSeek cloud removed (Brian's ruling, 2026-12-05):** The DeepSeek cloud API is no longer part of this ecosystem. Sonic (qwen-a3b on the local llama-server) is the base model for every agent; there are NO cloud fallback lanes. Any DeepSeek-cloud instructions, balance checks, API-key handling, or provider/fallback chains in the material below are RETIRED — do not follow them. Local DeepSeek-derived models (Einstein/REAP via Colibri, local DeepSeek-R1) are local fleet models and are unaffected.

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Production Alert Diagnostics

Pattern class: When `production_reactions.py --dry-run` returns "No active alerts to react to" but the underlying ecosystem may still have problems.

## Core Filter: What "Active" Means

The reaction engine's `get_active_alerts()` filters `production_alerts` on:
```sql
WHERE resolved = false AND acknowledged = false
```

**Only UNACKNOWLEDGED alerts are actionable by the engine.** If all alerts are acknowledged (even if unresolved), the engine correctly reports nothing to do — the work is in human hands.

Pitfall: Don't confuse "no unacknowledged alerts" with "everything is fine." Check `production_hourly` and process status for the real picture.

## Stale Data Detection

If `production_hourly` has entries but the latest `hour_bucket` is >2 hours old:
- **The tracking pipeline itself may be down** — not necessarily the services being monitored
- Verify the hourly collection cron/service is still running
- Check for NULL or zero values in recently collected buckets vs. missing buckets entirely
- **Process liveness ≠ data collection**: A running `production_tracker.py` PID does NOT guarantee new hourly buckets. The script can wedge inside `collect_all_metrics()` or `write_hourly()` while appearing healthy. If the bucket is stale AND the tracker process is running, investigate the script's execution path, DB queries, and connection state — not just process existence. See `references/2026-09-17-production-hourly-gap.md`.

## Process Liveness ≠ Functional Throughput

A process being RUNNING (PS state Ss/S+) does NOT mean it's producing output.
- Example: `vera_enricher.py` running (PID alive, started today) but `vera_throughput=0` — process is wedged, not hung
- Example: `production_tracker.py` running (PID alive) but `production_hourly` has no new buckets for 8+ hours — script wedged inside data collection, not producing monitoring data
- HUP signals (SIGHUP) may not recover a wedged process — only a full restart (kill + start) will
- Always cross-reference process existence with actual metric throughput OR monitoring data output before choosing remediation
- When troubleshooting a stale monitoring gap, check BOTH whether the process is alive AND whether its output (hourly buckets, throughput data) is actually advancing

## All-Zero Cascade — Systemic Failure Pattern

When ALL critical metrics hit zero simultaneously (revenue + vera + email), the cause is almost always systemic, not per-pipeline. **Check these FIRST before any pipeline-specific diagnostics** — they're faster and catch the root cause ~80% of the time:

1. **API keys / env vars** — check the relevant provider env vars are present (note: DEEPSEEK_API_KEY is retired — DeepSeek cloud was removed 2026-12-05, so there is no DeepSeek key state to diagnose). For the local model, test Sonic: `curl -s http://127.0.0.1:11439/health`.
2. **Service enabled vs active** — `systemctl is-enabled <service>` and `systemctl is-active <service>` are TWO checks. Disabled won't start without `systemctl enable`. A service can be inactive AND disabled. Check `email-tracker.service`, `msv-enrichment.service`, etc.
3. **Last activity timestamps** — `SELECT max(created_at) FROM people.email_tracking; SELECT max(enrolled_at) FROM oliabo_pipelines WHERE enrolled_by_user_id = 2;`. If timestamps are days/weeks old, the pipeline is dead, not slow.

**If steps 1-3 explain ALL zeros, skip per-pipeline diagnostics** — fixing systemic cause cascades recovery downstream. See `references/zero-cascade-checklist.md`.

## Cross-Table Verification Order

When investigating production health, check in this order:
1. `production_hourly` — what metrics actually show (latest values, staleness)
2. `production_alerts` — are there unacknowledged alerts? (resolved=false AND acknowledged=false)
3. Process list (`pgrep -f <name>` or `ps aux`) — is the process alive?
4. Throughput tables (e.g., `people.people.msv_date`, `velocity_events`) — is data actually flowing?
5. Then decide: skip (all nominal), restart (process alive but wedged), or escalate (confirmed dead)

## Daily Rollup Procedure

The production tracker daily rollup aggregates hourly metrics into daily totals and fires daily alerts.

### Script Location and Usage
```bash
python3 /home/agents/workspace/scripts/production_tracker.py --daily --date yesterday
```
- `--daily`: Force daily rollup calculation
- `--date DATE`: Specify date for rollup ('yesterday' or 'today', default: yesterday)

### Checking Rollup Results
After the rollup completes, query `ecosystem_central.production_daily` to see which metrics missed their daily targets:
```sql
SELECT pipeline_name, metric_name, daily_total, target_daily, attainment_pct
FROM production_daily
WHERE report_date = CURRENT_DATE - INTERVAL '1 day'
  AND attainment_pct < 70
ORDER BY attainment_pct;
```

### Key Daily Metrics Requiring Investigation
When `attainment_pct` falls below thresholds, investigate root causes:
- `revenue.revenue_day` — target: $164
- `revenue.revenue_hour` — target: $6.85
- `oliabo_leads.leads_produced_hour` — target: 45
- `oliabo_leads.leads_with_email_hour` — target: 40
- `email_engagement.email_engagement_hour` — target: 5
- `vera_enricher.vera_throughput` — target: 100 tasks/hr
- `oliabo_signups.personal_signups_daily` — target: 1.0
- `msv_pipeline.msv_lookup_throughput` — target: 2708 lookups/hr

### Log Output
Detailed execution output is logged to: `/tmp/production_tracker.log`

## Supported Pipelines

Reaction map for known metric → fix mappings (from production_reactions.py):
- `msv_pipeline.msv_enrich_throughput` → restart msv_scraper.py (HUP)
- `msv_pipeline.msv_enrich_completed_today` → restart msv_worker (HUP)
- `oliabo_leads.leads_produced_hour` → check people.pipelines feed
- `oliabo_leads.leads_with_email_hour` → check email enrichment pipeline
- `revenue.revenue_hour / revenue_day` → check flip_pipeline_deals + velocity_events
- `vera_enricher.vera_throughput` → restart vera worker
- `vera_enricher.backlog` → restart vera worker
- `email_engagement.emails_sent_hour` → check email sender

**⚠ Key mismatch trap:** If `production_alerts.pipeline_name` contains dots (e.g., `revenue.revenue_hour`), the reaction key becomes 2-dot (`revenue.revenue_hour.revenue_hour`) and MISSes the 1-dot reaction map. Dry-run will say "No reaction defined" even though fixes exist. Detection: `length(pipeline_name) - length(replace(pipeline_name, '.', ''))` → dot_count > 0. Workaround: execute reaction map functions manually by metric name. See `production-alert-response-workflow` pitfall "Alert pipeline_name field has embedded dots" and `references/alert-key-mismatch-sep18-2026.md`.

## Daily Rollup: New Escalations vs Hourly Noise

After running `production_tracker.py --daily --date today`, alerts may fire on metrics that ALREADY had critical hourly alerts. These are NOT new deltas — they are daily confirmations of ongoing failures.

**How to identify genuinely new daily escalations:**
- Query `production_alerts WHERE triggered_at >= (rollup_start_time)` — only these are NEW
- Compare against hourly alerts: if `revenue.revenue_hour` was already critical at 01:00 and 01:16 and 01:23, a 01:27 daily alert on `revenue.revenue_day` is a **daily-role confirmation**, not a new event
- New daily metrics (absent from hourly tracking) like `revenue.deals_sold_24h`, `revenue.flip_deals_24h`, `revenue.revenue_day` ARE new — they were never evaluated at daily granularity before

**Pitfall**: Do NOT report "5 new critical alerts" without classifying each as either (a) new daily-level evaluation of a known failure, or (b) a genuinely new escalation. Brian needs to know which requires a NEW decision vs which confirms an existing one.

**Pattern observed Sep 19 01:27 CDT**: 3 of 5 new daily alerts (`revenue_day`, `deals_sold_24h`, `flip_deals_24h`) were new daily-level evaluations of the already-known revenue-zero state. 2 (`personal_signups_daily`, `personal_signups_monthly`) were daily re-fires of existing critical signups status. Zero new decisions needed — escalation is a re-confirmation.

## Report Filter for Cron Verification

When reporting production_tracker results in a cron verification pass, report ONLY critical alerts that lack unacknowledged production_alerts rows. Warning-severity alerts are tracked but never reported standalone. If all critical alerts are already represented by unacknowledged rows → [SILENT]. See the Cron Verification Pass in `production-alert-response-workflow` for the full protocol.

## Cooldown Discipline

`should_escalate_to_brian()` checks `successbrian_outbox` for prior PRODUCTION ALERT messages within 6-hour cooldown per (pipeline, metric) pair. NEVER bypass this — it prevents 88x duplicate escalations in 24h.