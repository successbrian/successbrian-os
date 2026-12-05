---
name: sbos-24hr-monitor
description: 24/7 SBOS monitor with 15-min spot checks.
version: 1.0.0
author: Altair / SuccessBrianOS
tags: [monitoring, sbos, spotcheck, cron, self-healing, alerting]
category: devops
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# SBOS 24/7 Autonomous Monitor with Spot Check System

**Trigger:** Runs every 15 minutes via cron (`*/15 * * * *`). Monitors MSV production health, scraper fleet status, queue depth, and LLM provider availability. Self-heals by restarting services, resetting stuck tasks, and reseeding queues. Alerts on critical/degraded states.

**Authority:** Altair (VP Infrastructure) — this is the canonical 24/7 monitoring pipeline for the fleet.

---

## Architecture Overview

```
┌─────────────────────────────────────────────────────────────────┐
│                    SBOS 24/7 MONITOR                            │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐              │
│  │  Spot Check │──▶│  Self-Heal  │──▶│   Alert &   │              │
│  │  (15 min)   │   │  Engine     │   │   Log       │              │
│  └─────────────┘   └─────────────┘   └─────────────┘              │
│        │                  │                   │                    │
│        ▼                  ▼                   ▼                    │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────────┐            │
│  │  Metrics    │  │  Actions    │  │   Persistence   │            │
│  │  Collection │  │  (restart,  │  │  (PostgreSQL +  │            │
│  │             │  │   reseed,   │  │   Logs + Alerts)│            │
│  └─────────────┘  │   restart)  │  └─────────────────┘            │
└─────────────────────────────────────────────────────────────────┘
```

---

## Core Components

### 1. Spot Checker (`/home/successbrian/msv_spotcheck.py`)

**Runs every 15 minutes via cron.** Performs 6 health checks:

| Check | Metric | Thresholds | Action |
|-------|--------|------------|--------|
| **Hourly Rate** | MSV completions/hr | ≥400 healthy, <200 critical | Alert + reseed |
| **6hr Average** | Rolling avg/hr | ≥400 healthy | Alert |
| **Daily Total** | Completions today | ≥10,000 target | Alert |
| **Scraper Health** | Systemd services active | 8+ of 13 healthy | Restart failed |
| **Queue Depth** | Pending msv_scraper tasks | >1,000 healthy | Reseed if low |
| **LLM Router** | Free models available | 11 no-key models | Fallback chain |

**Output:** Structured JSON with overall status (healthy/degraded/critical) + per-check details.

### 2. Self-Healing Engine

**Automatic actions on degraded/critical:**

| Trigger | Action |
|---------|--------|
| Scraper service down | `systemctl restart <service>` |
| Stuck tasks (>10 min) | Reset to `pending` via `_reset_stuck()` |
| Queue empty | Manual SQL seeding (5000 tasks) |
| LLM provider 402/429/5xx | FreeLLMRouter auto-fallback |
| Browser context exhaustion | Browser restart (v3 scraper) |

### 3. Alert & Logging

- **Log file:** `/home/successbrian/logs/msv_spotcheck.log`
- **Cron log:** `/home/successbrian/logs/msv_spotcheck_cron.log`
- **Database:** `altair.msv_spotchecks` table (PostgreSQL)
- **Webhook:** Optional Discord/Slack via `MSV_ALERT_WEBHOOK` env var

**Alert levels:**
- **CRITICAL:** Hourly rate <200/hr, daily <5K, scraper count <4
- **WARNING:** Hourly rate <400/hr, daily <10K, scraper count <8
- **HEALTHY:** All metrics above thresholds

### 4. Outreach Campaign Monitoring (NEW)
**Monitors 4 active outreach campaigns via `successbrian_os.outreach_daily_metrics`.**

| Campaign | ID | Target Sends | Key Metric |
|----------|----|-------------|------------|
| oliabo-edina | 1 | 450/day | Sends, opens, clicks, confirms |
| gotbackup | 2 | 50/day | Sends, opens, clicks, confirms |
| trafficstreemz | 3 | 900/day | Sends, opens, clicks, confirms |
| drjerryzoom | 4 | 900/day | Sends, opens, clicks, confirms |

**Health status:** STALLED if zero sends for 24+ hours

**Query structure:**
```sql
SELECT sends, opens, clicks, confirms, revenue 
FROM successbrian_os.outreach_daily_metrics
WHERE campaign_id = {campaign_id} AND snapshot_date = '2026-09-20';
```

**Campaign ID is INTEGER (not string) in `successbrian_os.outreach_campaign_registry`.**

**Health check:**
- **STALLED:** Zero sends for 24+ hours (current state for all 4 campaigns)
- **ON_TRACK:** Sends within 50% of target daily sends
- **UNDER_TARGET:** Sends <50% of target daily sends
- **ACTIVE:** Sends >50% of target daily sends

**Health check query:**
```sql
SELECT COUNT(*) FROM successbrian_os.outreach_sends
WHERE campaign_id = {campaign_id} AND sent_at::date = '{yesterday}'
  AND lead_id IN (
    SELECT lead_id FROM public.email_recipients
    WHERE agent_id = '{key}' AND replied_at IS NOT NULL
  );
```

**Output:** Structured JSON with overall status (healthy/degraded/critical/STALLED) + per-campaign details

**Related scripts:** `/home/successbrian/scripts/sbos_outreach_monitor.py`

---

## Deployment

### Files

| File | Purpose |
|------|---------|
| `/home/successbrian/msv_spotcheck.py` | Core spot check logic (6 checks) |
| `/home/successbrian/msv_spotcheck.sh` | Cron wrapper (loads .env, runs python) |
| `/home/successbrian/setup_spotcheck_cron.sh` | Installs cron + systemd service |
| `/home/successbrian/sbos-monitor.service` | Systemd service for daemon mode |
| `/home/successbrian/logs/msv_spotcheck.log` | Alert log |
| `/home/successbrian/logs/msv_spotcheck_cron.log` | Cron execution log |

### Database Schema (`ecosystem_central.altair.msv_spotchecks`)

```sql
CREATE TABLE IF NOT EXISTS altair.msv_spotchecks (
    id BIGSERIAL PRIMARY KEY,
    check_time TIMESTAMP NOT NULL DEFAULT NOW(),
    overall_status VARCHAR(20) NOT NULL,
    checks JSONB NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_msv_spotchecks_time ON altair.msv_spotchecks (check_time DESC);
```

---

## Spot Check Details

### 1. Hourly Rate Check
```sql
SELECT COUNT(*) FROM people.tasks 
WHERE task_type IN ('msv_enrich', 'verified_msv_enrich') 
  AND status IN ('completed', 'done') 
  AND completed_at >= NOW() - INTERVAL '1 hour';
```
- **Healthy:** ≥400/hr (10K/day pace)
- **Degraded:** 200-399/hr
- **Critical:** <200/hr

### 2. 6-Hour Rolling Average
```sql
SELECT COUNT(*) / 6.0 FROM people.tasks 
WHERE task_type IN ('msv_enrich', 'verified_msv_enrich') 
  AND status IN ('completed', 'done') 
  AND completed_at >= NOW() - INTERVAL '6 hours';
```

### 3. Daily Total
```sql
SELECT COUNT(*) FROM people.tasks 
WHERE task_type IN ('msv_enrich', 'verified_msv_enrich') 
  AND status IN ('completed', 'done') 
  AND completed_at >= CURRENT_DATE;
```
- Target: 10,000/day

### 4. Scraper Health
Checks 13 services via `systemctl is-active`:
- 8 verified-msv-scraper@1..8
- 5 msv-scraper@1,5,10,15,20

### 5. Queue Depth
```sql
SELECT COUNT(*) FROM people.tasks 
WHERE task_type IN ('msv_enrich', 'verified_msv_enrich') 
  AND status = 'pending';
```
Also checks msv_scraper source_group specifically.

### 6. Free LLM Router
Verifies 11 no-key Kilo models available via FreeLLMRouter.

---

## Self-Healing Actions

| Trigger | Action | Cooldown |
|---------|--------|----------|
| Service down | `systemctl restart <service>` | 5 min |
| Stuck tasks (>10 min) | Reset to `pending` via `_reset_stuck()` | 10 min |
| Queue empty | Manual SQL seeding (5000 tasks) | 1 hr |
| LLM provider 402/429/5xx | FreeLLMRouter auto-fallback | Immediate |

---

## Cron Installation

```bash
# One-time setup
sudo /home/successbrian/setup_spotcheck_cron.sh

# Verifies:
# 1. Copies service file to /etc/systemd/system/
# 2. Reloads systemd
# 3. Enables and starts sbos-monitor
# 4. Adds */15 cron job
```

**Cron entry:**
```
*/15 * * * * /home/successbrian/msv_spotcheck.sh >> /home/successbrian/logs/msv_spotcheck_cron.log 2>&1
```

**Wrapper script** (`/home/successbrian/msv_spotcheck.sh`):
```bash
#!/usr/bin/env bash
cd /home/successbrian
source /home/successbrian/.env 2>/dev/null || true
python3 /home/successbrian/msv_spotcheck.py
```

---

## Spot Check Results Format

```json
{
  "timestamp": "2026-08-23T23:11:06.935585",
  "overall": "critical",
  "checks": {
    "hourly_rate": {"value": 51, "threshold_min": 400, "threshold_critical": 200, "status": "critical"},
    "hourly_rate_6h": {"value": 243, "threshold_min": 400, "status": "degraded"},
    "daily_total": {"value": 3431, "target": 10000, "status": "degraded"},
    "pending": {"value": 2239003, "details": {...}, "status": "healthy"},
    "scraper_health": {"healthy": 13, "total": 13, "details": {...}, "status": "healthy"},
    "queue_depth": {"value": 2229661, "status": "healthy"}
  }
}
```

---

## Related Skills

- `msv-scraper-optimization` — scraper internals, Cloudflare avoidance
- `ecosystem-orchestration` — daily rhythm, FreeLLMRouter, SBOS storage
- `forensic-search` — research pipeline for debugging
- `free-llm-router` — LLM provider fallback chain

---

## Reference Files

- `references/anythingllm-conflict-audit.md` — Pattern for detecting AnythingLLM hotdir drift vs live PostgreSQL/A2A state (hardware obsolescence, missing DBs, stale agent names, stub files)
- `references/outreach-monitor-2026-09-20.md` — Outreach campaign monitoring results from 2026-09-20 (all 4 campaigns STALLED, zero sends, zero engagement)

| Path | Description |
|------|-------------|
| `/home/successbrian/msv_spotcheck.py` | Core spot check logic (6 checks) |
| `/home/successbrian/msv_spotcheck.sh` | Cron wrapper (loads .env, runs python) |
| `/home/successbrian/setup_spotcheck_cron.sh` | Installs cron + systemd service |
| `/home/successbrian/sbos-monitor.service` | Systemd service for daemon mode |
| `/home/successbrian/logs/msv_spotcheck.log` | Alert log |
| `/home/successbrian/logs/msv_spotcheck_cron.log` | Cron execution log |

---

## Verification

```bash
# Manual run
python3 /home/successbrian/msv_spotcheck.py

# Check cron
crontab -l | grep msv_spotcheck

# Check logs
tail -f /home/successbrian/logs/msv_spotcheck.log

# Check DB
psql -d ecosystem_central -c "SELECT * FROM altair.msv_spotchecks ORDER BY check_time DESC LIMIT 5;"
```

---

## Related Skills

- `msv-scraper-optimization` — scraper internals, Cloudflare avoidance
- `ecosystem-orchestration` — daily rhythm, FreeLLMRouter, SBOS storage
- `forensic-search` — research pipeline for debugging
- `free-llm-router` — LLM provider fallback chain