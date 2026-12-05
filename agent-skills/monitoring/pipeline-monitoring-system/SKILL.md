---
name: pipeline-monitoring-system
description: "Proactive pipeline monitoring with metrics logging, incident tracking, and early warning system"
version: 3.0.0
author: Altair
license: MIT
tags: [monitoring, pipeline, observability, incident-tracking, metrics, reporting]
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Pipeline Monitoring System

## Overview

A comprehensive monitoring system for the pipeline ecosystem that provides:
- Quantitative metrics logging to PostgreSQL
- Proactive early warning detection
- Incident tracking with resolution database
- Trend analysis for degradation detection
- Data quality monitoring (dead-end ratios, query quality)
- Daily lead generation reporting

## Key Components

### 1. Database Tables (in ecosystem_central)

- `monitoring_pipeline_metrics` - Quantitative metrics
- `monitoring_incidents` - Incident tracking
- `monitoring_incident_resolutions` - Reusable resolutions
- `monitoring_query_quality_log` - Query quality feedback
- `monitoring_system_health` - Health check snapshots

### 2. Scripts

- `pipeline_watchdog_v2.py` - Enhanced watchdog with proactive detection
- `deep_research_loop.py` (updated) - Batch size 50, fetch error retry, metrics logging
- `pipeline_improver.py` (updated) - Metrics logging, dead-end ratio tracking
- `daily_lead_report.py` - Daily comprehensive reporting (6:30am)

### 3. Monitoring Functions

```python
# Log metrics
log_metric(system_name, metric_name, value, unit="", severity="info", extra_data=None)

# Log health checks
log_health(system_name, check_name, status, value, threshold, message)

# Record incidents
record_incident(incident_type, system_name, severity, title, description)

# Resolve incidents
resolve_incident(incident_id, resolution, root_cause, lessons_learned, category)
```

## Pipeline Pulse — 30-Minute Health Checks (Jul 28, 2026)

`/home/successbrian/scripts/pipeline_pulse.py` — runs every 30 minutes via crontab. Unlike the watchdog (which checks process health), Pipeline Pulse checks DATA FLOW:

- **SearXNG throughput**: completions/hr, failure rate, pending backlog
- **Counter freshness**: are pipeline_counters being updated or stale?
- **Task velocity**: is pending growing faster than completions?

**When it detects a failure, it auto-creates an SBOS goal.** The orchestrator then converts that goal → project → task → CrewAI fixer executes. Failure detected in 30 minutes instead of 7 days.

### Alert Thresholds
| Metric | Threshold | Action |
|--------|-----------|--------|
| Completions/hr | < 10 | CRITICAL — pipeline dead |
| Failure rate | > 30% | HIGH — check worker |
| Counter staleness | > 4 hours | HIGH — counter process stuck |
| Zero completions | > 2 hours | CRITICAL — no throughput |

### Pipeline Scale (Jul 28, 2026)
- 6.6M total tasks in people.tasks
- 4.2M pending, growing ~194K/day
- 500K completed (7.5% completion rate)
- 116K failed
- Jul 24-27: ZERO completions for 4 days — undetected until now

### Holehe Diagnostic Pattern
The holehe pipeline has TWO separate systems:
- **holehe_social_finder.py** (PID 4973): Processes people.people records directly, runs 24/7. Works fine.
- **holehe_enrich tasks in people.tasks**: 10,822 stuck in_progress for 267+ hours. Different pipeline that died.

Diagnosis: check BOTH systems. Reset stuck tasks with:
```sql
UPDATE people.tasks SET status = 'pending' 
WHERE task_type = 'holehe_enrich' AND status = 'in_progress';
```

## Holehe 24-Hour Optimization Monitor

`/home/successbrian/scripts/holehe_monitor.py` — runs every 30 minutes. Watches daemon health, task throughput, and stuck detection. After 24 hours, auto-generates optimization report with SBOS goals for detected issues.

Checks:
- Daemon process alive (pgrep holehe_social_finder)
- Task completions/hr
- Stuck tasks (>2h in_progress)
- People records remaining to process

After 24h: auto-creates recommendations as SBOS goals (add workers, auto-restart, auto-reset).

## Enrichment Quality Gate — Volume Reduction

The enrichment pipeline wastes 85-99% of compute on dead-end leads. The quality gate (`/home/successbrian/scripts/enrichment_quality_gate.py`) filters leads BEFORE enrichment tasks are created, reducing volume by 80-85% while improving quality output.

See `social-lead-enrichment-pipeline` skill for full gate documentation and metro priority configuration.

## Early Warning Thresholds

| Metric | Warn | Alert |
|--------|------|-------|
| Fresno last addition | 2h | 4h |
| Unharvested tasks | 1,000 | 5,000 |
| Dead-end ratio | 70% | 85% |
| Query acceptance | 30% | 15% |
| Stuck queries | 60min | 90min |

## Real-World Incident Resolution (2026-07-25)

**Incident**: Fresno growth stalled (25+ hours since last addition)

**Root Cause**: 
- Deep research loop batch size was too small (5 results/run)
- With 25,559 unprocessed results, would take 35+ days to clear
- Fetch errors were not being retried
- 1,400 failed insert queue items were blocking the pipeline

**Resolution Applied**:
1. Increased deep_research_loop batch size from 5 to 50
2. Added fetch error retry logic (retry after 24h)
3. Cleaned up stale failed insert queue items
4. Added proactive backlog monitoring to watchdog v2

**Effectiveness**: 90%

**Pitfall**: The deep_research_loop makes HTTP requests to external URLs with a 60s timeout. With batch_size=50, this can take up to 50 minutes. Consider:
- Using a faster model for URL content extraction
- Caching URL content locally
- Parallelizing URL fetches
- Reducing batch_size if external requests are slow

### 🚨 PITFALL: Lyra Monitoring Wrong Service Names

**Problem**: Lyra's `check_systemd_services()` in `lyra_pipeline_monitor.py` was checking for service names that don't exist or have been renamed, causing false-positive failure alerts.

**Wrong names Lyra was checking**:
- `vera-enricher` (dash) → actual service is `vera_enricher` (underscore)
- `people-discovery-api` → actual service is `people-discovery-swarm`
- `msv-redis-bridge` → intentionally deprecated, replaced by unified pipeline
- `pf-fastpeoplesearch` → intentionally deprecated

**Fix**: Update the services list in `lyra_pipeline_monitor.py` to match actual systemd unit names. Remove deprecated services. Use underscores not dashes.

**Detection**: When Lyra reports "6 failed services" but `systemctl list-units --type=service --state=running` shows 21+ enrichment services active, check the service name mismatch first.

**Prevention**: When renaming or deprecating a systemd service, update Lyra's monitoring list in the same commit. The monitoring check is only as good as the names it uses.

### 🚨 PITFALL: pipeline_health Table Empty Since Jul 5

**Problem**: The `pipeline_health` table in `ecosystem_central` has been empty since July 5, 2026. Services that should be writing health metrics to this table are not doing so, leaving the monitoring system blind to pipeline health.

**Root Cause**: The shared enrichment services (msv-worker, enrichment-worker, scout-worker, health-api, watchdog) were deployed without a health metrics writer that populates the `pipeline_health` table. The health API (`/health`, `/metrics` endpoints) serves real-time data via HTTP but doesn't persist it to PostgreSQL.

**Fix**: Add a health metrics writer to the watchdog or health API that inserts rows into `pipeline_health` on each poll cycle. The watchdog already polls every 60s — it should write the results to the DB.

**Detection**: Query `SELECT COUNT(*) FROM pipeline_health WHERE recorded_at > NOW() - INTERVAL '1 day';` — if 0, the writer is missing or broken.

**Prevention**: Any new monitoring endpoint should have a corresponding DB writer. The health API is for real-time dashboards; `pipeline_health` is for historical trend analysis. Both are needed.

## Daily Reporting System

The daily lead generation report provides comprehensive metrics on pipeline performance, enrichment status, and data quality across ALL campaigns (Fresno, Lidy's Edina, BG Wealth, Mack Mills, Legacy Builders, Sipology, LiveGood, Dr. Jerry Zoom, MunchEye, Got Backup).

### Campaigns Tracked
- **Fresno Tax Lien Probate** - 84,755+ leads (Minnesota tax lien properties)
- **Lidy's Edina Meetings** - MLM distributor recruitment in Edina, MN
- **BG Wealth, Mack Mills, Legacy Builders, Sipology** - Various lead generation campaigns
- **LiveGood, Dr. Jerry Zoom, Got Backup, MunchEye** - Health/wellness, medical malpractice, backup campaigns

### Metrics Tracked

| Category | Key Metrics |
|----------|-------------|
| Lead Generation | total_leads, total_raw_leads, daily_growth, people_queued, people_inserted |
| Enrichment | msv_enriched, email_ratio, with_primary_email |
| Relationships | personal_connections, social_profiles, mlm_affiliations |
| Lead Scoring | total_lead_score, high_value_leads, avg_lead_score |
| Query Quality | deepseek_done, qwen_done, unharvested_tasks, dead_end_ratio |

### Database Sources
- `leads_db.campaign_progress` - Campaign-level lead counts
- `leads_db.leads_raw` - Raw leads with oliabo_category
- `people_unified.olibo_edina_leads` - Edina-specific leads
- `ecosystem_central.monitoring_pipeline_metrics` - Enrichment and quality metrics

### Usage Examples

```bash
# Run manually
python3 /home/successbrian/scripts/daily_lead_report.py

# View JSON report
cat /home/successbrian/daily_reports/report_$(date +%Y-%m-%d).json | jq .
```

## Usage

### Load the skill
```
/skill pipeline-monitoring-system
```

### Check system health
```python
# Query recent metrics
SELECT system_name, metric_name, metric_value, severity, recorded_at
FROM public.monitoring_pipeline_metrics
WHERE recorded_at > NOW() - INTERVAL '1 hour'
ORDER BY recorded_at DESC;
```

### Check open incidents
```python
SELECT id, incident_type, severity, title, detected_at
FROM public.monitoring_incidents
WHERE status = 'open'
ORDER BY detected_at DESC;
```

## Cron Schedule

```
*/15 * * * * /usr/bin/python3 /home/successbrian/scripts/pipeline_watchdog_v2.py
*/10 * * * * /usr/bin/python3 /home/unified_people_pipeline/scrapers/deep_research_loop.py
*/30 * * * * /usr/bin/python3 /home/successbrian/scripts/pipeline_improver.py
30 6 * * * /usr/bin/python3 /home/successbrian/scripts/daily_lead_report.py >> /home/successbrian/logs/daily_lead_report.log 2>&1
```

## Troubleshooting

### Monitoring Commands

```bash
# Check unprocessed results count
psql -h 127.0.0.1 -U successbrian -d people_unified -c \
  "SELECT COUNT(*) FROM pipeline.searxng_results WHERE processed_at IS NULL"

# Check deep research queue
psql -h 127.0.0.1 -U successbrian -d people_unified -c \
  "SELECT COUNT(*) FROM pipeline.searxng_query_queue WHERE status='pending'"

# Check pipeline backlog
psql -h 127.0.0.1 -U successbrian -d people_unified -c \
  "SELECT COUNT(*) FROM people.insert_queue WHERE status='pending'"
```

## References

- [Daily Reporting System](references/daily-reporting.md) - Comprehensive documentation of the daily lead generation report
- [Campaign Database Queries](references/campaign-tracking.md) - Database queries for each campaign
- [Deep Research Loop Performance](references/deep-research-loop-performance.md) - Detailed analysis of the Fresno growth stall incident and optimization recommendations

## Session Notes
- Date: 2026-07-25
- Issue: deep_research_loop.py timing out on external HTTP requests
- Fix: Increased batch size, added retry logic, cleaned up queue
- Status: Resolved (Fresno growth resumed)