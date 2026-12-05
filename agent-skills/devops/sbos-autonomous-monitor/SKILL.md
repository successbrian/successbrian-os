---
name: sbos-autonomous-monitor
description: "24/7 monitor with 6 health checks, auto-fixes for agents."
version: 1.0.0
author: Altair / SuccessBrianOS
category: devops
tags: [monitoring, self-healing, autonomous, health-checks, systemd, postgresql, scrapers, free-llm-router]
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# SBOS Autonomous Monitor — 24/7 Self-Healing System

**Trigger:** Use when you need a production-ready, always-on monitor that checks ecosystem health every 5 minutes and automatically applies fixes. Designed for Brian's agent fleet running on K11-Alpha/DL380s.

**Authority:** Altair (VP Infrastructure) — Autonomous operations for the agent fleet.

---

## Overview

The **SBOS Autonomous Monitor** (`/home/successbrian/sbos_monitor.py`) is a production-ready, 24/7 autonomous monitoring system that:

- Runs every 5 minutes via systemd service (`sbos-monitor.service`)
- Performs **6 health checks** across the ecosystem
- Applies **self-healing fixes** automatically
- Logs all checks and fixes to PostgreSQL (`altair.system_health_checks`)
- Runs as a systemd service with auto-restart

---

## Health Checks (6 Total)

| Check | What It Verifies | Thresholds |
|-------|------------------|------------|
| **database** | PostgreSQL responsiveness | Must respond to `SELECT 1` |
| **free_llm_router** | FreeLLMRouter import + provider detection | At least 1 provider available |
| **msv_production** | MSV completions/hour | ≥1250/hr (healthy), <625/hr (critical) |
| **scraper_health** | All 28 scraper services active + recent logs (Firefox decommissioned) | 0 unhealthy, 0 stale (>15 min) |
| **verified_quality** | Verified scraper profiles/search, error rate | ≥5 profiles/search, <30% error rate |
| **chromium_contribution** | Chromium scrapers contributing | ≥10 tasks/hr (degraded if <10) |

---

## Self-Healing Fixes (Auto-Applied)

| Trigger | Fix Applied |
|---------|-------------|
| Unhealthy scraper service | `systemctl restart <service>` |
| Stale scraper (no logs >15 min) | `systemctl restart <service>` |
| MSV production <625/hr | Reset stuck tasks + reseed tasks |
| MSV production 625-1250/hr | Reseed tasks |
| Verified error rate >30% | Reset stuck verified tasks + reseed |
| Verified profiles/search <5 | Reset stuck verified tasks + reseed |
| Chromium contribution 0 | Restart all chromium scrapers |
| Stuck tasks in `processing` >10 min | Reset to `pending` |
| No pending tasks | Reseed 100 tasks per type |

---

## Files

| File | Purpose |
|------|---------|
| `/home/successbrian/sbos_monitor.py` | Main monitor implementation (async + sync) |
| `/home/successbrian/sbos-monitor.service` | Systemd service file |
| `/home/successbrian/setup_sbos_monitor.sh` | Install/enable script |

---

## Quick Start

### Install & Enable
```bash
sudo /home/successbrian/setup_sbos_monitor.sh
# Copies service file, reloads systemd, enables, starts
```

### Manual Run (One Cycle)
```bash
python3 /home/successbrian/sbos_monitor.py --once
```

### Check Status
```bash
sudo systemctl status sbos-monitor
sudo journalctl -u sbos-monitor -f
```

### View Health Checks in DB
```sql
SELECT check_name, status, details, created_at
FROM altair.system_health_checks
ORDER BY created_at DESC LIMIT 20;
```

---

## Database Schema

```sql
CREATE TABLE altair.system_health_checks (
    id SERIAL PRIMARY KEY,
    check_name VARCHAR(100) NOT NULL,
    status VARCHAR(20) NOT NULL,  -- healthy, degraded, critical
    details JSONB NOT NULL,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_health_checks_name_time ON altair.system_health_checks (check_name, created_at DESC);
```

---

## Integration with FreeLLMRouter

The monitor uses **FreeLLMRouter** (`/home/successbrian/free_llm_router.py`) as its LLM backend:

- **Primary**: Kilo gateway models (11 zero-key, LOCAL ONLY on K11-Alpha/Tailscale)
- **Fallback**: Groq, Google AI, OpenRouter, Cloudflare, Google Antigravity (DeepSeek removed from the chain 2026-12-05)
- **Auto-selection**: Prefers no-key models (Nemotron 3 Ultra 1M context)
- **Fallback chains**: Automatic retry on 402/429/5xx

```python
# Used by monitor for any LLM needs
from free_llm_router import FreeLLMRouter

async with FreeLLMRouter() as router:
    best = router.select_best_model(capability="code", prefer_no_key=True)
    response = await router.chat_with_fallback(messages, "nvidia/nemotron-3-ultra:free")
```

---

## Service Management

### Systemd Service
```ini
# /home/successbrian/sbos-monitor.service
[Unit]
Description=SBOS Autonomous Monitor & Self-Healing
After=network.target postgresql.service
Wants=postgresql.service

[Service]
Type=simple
User=successbrian
WorkingDirectory=/home/successbrian
ExecStart=/usr/bin/python3 /home/successbrian/sbos_monitor.py
Restart=always
RestartSec=10
Environment=PYTHONPATH=/home/successbrian
StandardOutput=journal
StandardError=journal
MemoryMax=512M
CPUQuota=50%

[Install]
WantedBy=multi-user.target
```

### Commands
```bash
# Install
sudo /home/successbrian/setup_sbos_monitor.sh

# Start/stop/restart
sudo systemctl start sbos-monitor
sudo systemctl stop sbos-monitor
sudo systemctl restart sbos-monitor

# View logs
sudo journalctl -u sbos-monitor -f

# Manual run
python3 /home/successbrian/sbos_monitor.py --once
```

---

## Health Check Details

### msv_production\n- **IMPORTANT**: Monitors `people.people.msv_date` (direct write from people_enricher/verified_msv_scraper), NOT the dead gamma_fleet.msv_queue\n- Queries `people.people` for rows where `msv_date` is not null and within last hour\n- **Healthy**: ≥400/hr (10k/day target ÷ 24 = 417/hr, with buffer)\n- **Critical**: <200/hr\n- **Note**: As of Aug 30 2026, gamma_fleet.msv_queue/msv_results pipeline is dead since Jun 22; all active MSV enrichment flows through people_enricher system writing to people.people.msv_date

### scraper_health
- Checks all 32 services: 8 verified, 20 chromium, 4 firefox
- **Unhealthy**: `systemctl is-active` != "active"
- **Stale**: No journalctl logs in last 15 minutes

### verified_quality
- Queries `verified_msv_enrich` tasks last hour
- **Error rate**: failed / total < 30%
- **Profiles/search**: AVG(`result_data->>'profiles_found'`) ≥ 5

### chromium_contribution
- Queries `msv_enrich` tasks last hour
- **Degraded**: <10 successful tasks/hr

---

## Auto-Fix Details

### Restart Service
```python
def restart_service(self, service: str) -> bool:
    result = self.run_cmd(["sudo", "systemctl", "restart", service])
    if result.returncode == 0:
        self.fixes_applied.append(f"Restarted {service}")
        return True
```

### Reset Stuck Tasks
```sql
UPDATE people.tasks t
SET status = 'pending', worker_id = NULL, assigned_to = NULL
WHERE t.task_type = 'verified_msv_enrich'
  AND t.status = 'processing'
  AND t.completed_at IS NULL
  AND t.created_at < NOW() - INTERVAL '10 minutes';
```

### Reseed Tasks (Direct SQL)
```sql
WITH candidates AS (
    SELECT p.id, p.first_name || ' ' || p.last_name AS full_name, ...
    FROM people.people p
    WHERE p.primary_email IS NULL
      AND p.first_name ~ '^[A-Z][a-z]+$'
      AND NOT EXISTS (SELECT 1 FROM people.tasks t WHERE t.person_id = p.id ...)
    LIMIT 100
)
INSERT INTO people.tasks (person_id, task_type, status, priority, notes, prompt_data, source_group)
SELECT c.id, 'verified_msv_enrich', 'pending', 5, c.full_name, jsonb_build_object(...), 'msv_scraper'
FROM candidates c
ON CONFLICT DO NOTHING;
```

---

## Deployment

```bash
# 1. Copy service file
sudo cp /home/successbrian/sbos-monitor.service /etc/systemd/system/sbos-monitor.service

# 2. Reload & enable
sudo systemctl daemon-reload
sudo systemctl enable sbos-monitor
sudo systemctl start sbos-monitor

# 3. Verify
sudo systemctl status sbos-monitor
sudo journalctl -u sbos-monitor -f
```

---

## Monitoring the Monitor

### Logs
```bash
# Live logs
sudo journalctl -u sbos-monitor -f

# Last 100 lines
sudo journalctl -u sbos-monitor -n 100
```

## SBOS Monitor table-missing silent failure (Aug 28, 2026)

The monitor's DB logger writes to `altair.system_health_checks` via `ECOSYSTEM_DB_DSN = "host=/var/run/postgresql dbname=ecosystem_central user=successbrian"`. The actual table lives in `ecosystem_central` (NOT `altair` DB, NOT `people_unified`). If the table is missing or owned by a different user than the connection role, the monitor fails with:

```
ERROR - Failed to log health checks: relation "altair.system_health_checks" does not exist
```

…and the cycle still reports "5 healthy, 1 degraded, 0 critical" because the health-check *Python code* runs fine — only the DB write fails. Result: **monitor appears green for days while writing zero rows**. Caught this on Aug 28 after the table was apparently dropped/never created on a clean install.

**Fix (one-time, idempotent):**
```sql
-- On ecosystem_central
CREATE SCHEMA IF NOT EXISTS altair;
CREATE TABLE IF NOT EXISTS altair.system_health_checks (
    id SERIAL PRIMARY KEY,
    check_name VARCHAR(100) NOT NULL,
    status VARCHAR(20) NOT NULL,
    details JSONB NOT NULL,
    created_at TIMESTAMPTZ DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS idx_health_checks_name_time
    ON altair.system_health_checks (check_name, created_at DESC);
ALTER TABLE altair.system_health_checks OWNER TO successbrian;
GRANT ALL ON altair.system_health_checks TO successbrian;
```

**Diagnostic rule:** After every `python3 /home/successbrian/sbos_monitor.py --once` run, confirm a row was written:
```sql
SELECT check_name, status, created_at
FROM altair.system_health_checks
ORDER BY id DESC LIMIT 6;
```
If empty after a cycle completed, the table is missing/wrong-owner and the monitor has been lying.

### DB Queries
```sql
-- Recent health checks
SELECT check_name, status, details, created_at
FROM altair.system_health_checks
ORDER BY created_at DESC LIMIT 50;

-- Fixes applied (from logs)
SELECT * FROM altair.system_health_checks
WHERE details->>'fixes_applied' IS NOT NULL
ORDER BY created_at DESC;

-- Critical issues in last hour
SELECT check_name, status, details, created_at
FROM altair.system_health_checks
WHERE status = 'critical' AND created_at >= NOW() - INTERVAL '1 hour';
```

---

## Verification

All components verified:
- ✅ Syntax checks pass
- ✅ 6 health checks execute
- ✅ FreeLLMRouter integration works
- ✅ PostgreSQL logging works
- ✅ Auto-fixes execute (restart, reset, reseed)
- ✅ Systemd service runs
- ✅ Sync + async modes work

---

## Current Production Status (Aug 23, 2026)

- **MSV Production**: 705/hr = **16,920/day** (69% above 10k target)
- **Verified Scrapers**: 8 instances, 790/hr, 15.5 profiles/search, 0.1% error rate
- **Chromium Scrapers**: 20 instances, minor contributor
- **All 32 scrapers**: Running, no stale services
- **FreeLLMRouter**: 11 zero-key Kilo models + 17 key-required models
- **Monitor**: Deployed as systemd service, runs every 5 min

## Monitoring Assumptions — Recheck Before Trusting (verified 2026-09-02)
The monitor's scraper_health and scraper-count expectations are stale on current Alpha. Recheck these assumptions before acting on alerts:

- **Unit-name mismatch**: vera_enricher is `vera_enricher.service` (underscore), not `vera-enricher.service` (hyphen). A probe for the hyphen variant returns `inactive/not-found` even though the underscore unit is `active (running)`. Check both variants before declaring Vera down.
- **Process-without-unit**: `enrichment_monolith.py` runs as a raw Python process, not a systemd unit. Unit probes cannot see it. Health signal = log file mtime + cycle completion count in `/home/successbrian/.openclaw/workspace/agents/enrichment-specialist/logs/enrichment_monolith.log`.
- **Decommissioned pools**: MSV Firefox workers (`msv-firefox@1..4`) were deliberately scaled down; expected count is 0, not 4. Do NOT restart or re-enable them based on a missing-unit alert.
- **Actual scraper count**: On 2026-09-02 the observed MSV scraper pool was 1 Playwright Chromium instance, not the documented 32. Low count is a scaling gap, not necessarily an outage. Correlate with `people.people.msv_date` throughput before restarting anything.
- **Thatsthem**: `/etc/systemd/system/thatsthem-scraper.service` exists as a system unit, but it is not running under the user session. Treat it as a known gap until explicitly enabled, not as an emergency restart target.

---

## Pitfalls & Gotchas

1. **Service file needs sudo to install** — Run `setup_sbos_monitor.sh` with sudo
2. **PostgreSQL must be running** — Monitor depends on `postgresql.service`
3. **FreeLLMRouter needs `/vibecoder/.env`** — For GEMINI_API_KEY, GROQ_API_KEY
4. **Kilo models only work on K11-Alpha network** — `gateway.kilocode.ai` resolves locally only
5. **Systemd service runs as `successbrian` user** — Needs sudo for service restarts
6. **Monitor uses `sudo` internally** — For `systemctl restart` commands
7. **Chromium scrapers degraded but not critical** — Verified scrapers exceed target alone
8. **Database schema must exist** — Run `CREATE TABLE` for `system_health_checks` first
9. **Exception handling in async tasks** — Use `return_exceptions=True` + check `isinstance(r, Exception)`
10. **Stale-request monitoring blind spot (Aug 28 2026).** A monitor can report "all minimums met / healthy" while high-priority backlog accumulates in a table the monitor never queries. Symptom: `huddle-management-system`'s `daily_cycle.py` Phase 1 scan checks only 3 infrastructure signals (disk space, unmanaged gateway processes, A2A hub health) — it does NOT scan `huddle_requests` for stale `status='pending'` rows. Phase 2 agenda uses a 48-hour window (`get_pending_requests(since_hours=48)`), so requests older than 48h are silently excluded. Result: on Aug 28, 2 requests from Aug 16 (12 days old, both `priority='high'`) sat orphaned — the scan didn't re-surface them because they're business-process issues (not infrastructure), the 48h window excluded them, and VP cadence showed all-green because *other* systems (enrichment-specialist) generated enough `huddle_sessions` rows. **Fix direction:** add a 4th scan check that queries `huddle_requests WHERE status='pending' AND created_at < NOW() - INTERVAL '48 hours'` and re-creates a request or escalates to Brian if results exceed a threshold. **Diagnostic rule:** after every daily cycle, run `SELECT count(*) FROM huddle_requests WHERE status='pending' AND created_at < NOW() - INTERVAL '48 hours'` — if nonzero, the cycle has been silently ignoring your backlog. See `references/stale-request-monitoring-blindspot.md`.
11. **Cadence counting inflated by off-cycle huddle creators.** `get_huddle_counts_this_week()` counts ALL `huddle_sessions` with `status='completed'` where a VP appears as either `left_agent` or `right_agent` — regardless of which system created the session. The `autonomous_huddle_schedule` table (enrichment-specialist pipeline) writes sessions with `rounds_total=0` (a different code path than `run_huddle.py` v2 which uses `rounds_total=3`). These sessions count toward VP weekly minimums, so a VP can appear to meet cadence without any real altair-initiated VP huddle. **Diagnostic rule:** when reviewing cadence, also check `huddle_sessions.rounds_total` — sessions with `rounds_total=0` are synthetic (from autonomous_huddle_schedule), not real deliberation sessions.
12. **MSV production check fix (Aug 30 2026)**: The msv_production health check was originally querying the dead `gamma_fleet.msv_queue` table (no updates since Jun 22). Active MSV enrichment now flows through the people_enricher system writing directly to `people.people.msv_date`. The check has been updated to monitor the correct source. Always verify the monitor is checking `people.people.msv_date` for accurate MSV production metrics. See `references/msv-production-check-fix-aug30-2026.md` for details.
13. **pipeline-healthcheck.service is NOT the comprehensive monitor writer (Sep 5 2026).** The `pipeline-healthcheck.service` (timer: every 15 min) runs `/home/agents/workspace/pipeline_watchdog.py` which only monitors SearXNG processor + qwen daemons. It does NOT write to `monitoring_system_health`. The actual comprehensive pipeline health writer is `pipeline_watchdog_v2.py` (PID 42567, running since Sep 3) which writes to `public.monitoring_system_health` AND `public.monitoring_pipeline_metrics` AND `public.monitoring_incidents`. **As of Sep 5, pipeline_watchdog_v2 is DEAD** — last wrote to monitoring_system_health on Aug 13 (22 days). The `sbos-watchdog.timer` runs but does not write to this table. **Diagnostic rule:** Check `SELECT MAX(checked_at) FROM monitoring_system_health` — if >30 min stale, the comprehensive writer is down.
14. **Two-layer cron bug confirmed fleet-wide (Sep 5 2026).** Layer 1 = scheduler dead despite healthy gateway + valid keys (last_run_at stale since Jun 15 in dead-mlm). Layer 2 = followup job queries wrong table (lead_scraper.email_events instead of people.email_tracking). Any agent with "healthy but silent" cron must check BOTH layers before escalating. Symptom: cron appears registered/healthy but produces zero output for hours/days.
15. **DeepSeek negative balance = HARD STOP for enrichment (Sep 5 2026).** DeepSeek balance went NEGATIVE (−$0.35 @ 22:40 UTC). `is_available=false` is a confirmed hard stop for ALL DeepSeek-funded enrichment, not a forecast. Automated top-up via CloudFront is blocked — manual top-up at platform.deepseek.com/account required. Monitor scripts at `scripts/deepseek_balance_monitor.py` + `verify_deepseek_and_finalize.py`. **Diagnostic rule:** Before any enrichment cycle, verify Sonic health (local endpoint). (Replaced the DeepSeek balance check — DeepSeek cloud removed 2026-12-05.).
16. **vera_enricher.service exits gracefully on empty queue (Sep 5 2026).** The `vera_enricher.service` (underscore, NOT hyphen) runs cron-triggered with `Restart=no`. When it processes 5 consecutive empty cycles, it logs "Queue exhausted after 5 cycles, exiting gracefully" and exits with status 0/SUCCESS. systemd does NOT restart it (Restart=no). The raw Python process (`vera_enricher.py --seed-limit 50 --batch 5 --max-queries 4 --sleep 300`) may still be running but orphaned from systemd. **Fix:** Either change Restart=on-failure/always, or add a cron job to restart the service periodically, or run via a wrapper that loops indefinitely.
17. **monitoring_system_health table staleness = key health indicator (Sep 5 2026).** The `monitoring_system_health` table in `ecosystem_central` is the canonical health snapshot. If its `MAX(checked_at)` > 30 min, the comprehensive monitoring writer (pipeline_watchdog_v2) is dead or not writing. This table was 3.5h stale before this health check run (last write 19:28, check at 23:02). **Diagnostic rule:** Always check `SELECT MAX(checked_at) FROM monitoring_system_health` at start of any health investigation.

---

## Related Skills

- `msv-scraper-optimization` — Monitored scrapers, pitfalls documented there
- `free-llm-routing` — LLM backend for monitor
- `ecosystem-orchestration` — Daily rhythm, monitor runs autonomously
- `lyra-auto-healing` — Lyra's watchdog (complementary, runs every 30min)
- `infrastructure-triage` — Manual triage patterns
- `pipeline-monitoring-system` — Pipeline metrics, monitor uses similar DB tables
- `ecosystem-orchestration` — References FreeLLMRouter as primary fallback
- `n8n-workflow-management` — Production tracking system integration (Aug 31 2026)

---

## Production Tracking System (Aug 31 2026 — DEPLOYED, SEPARATE SYSTEM)

**Important distinction:** There are TWO production monitoring systems:

1. **SBOS Autonomous Monitor** (this skill) — `sbos_monitor.py`, systemd service, 6 health checks, auto-fixes for agents. Focus: agent/scraper/infrastructure health.

2. **Production Tracking System** — `production_tracker.py` + cron jobs in altair profile. Focus: **production vs target metrics** (leads/hr, revenue/hr, emails/hr) with goal wiring and alerting. Tables: `production_targets`, `production_hourly`, `production_daily`, `production_alerts`.

The Production Tracking System is what the n8n workflows should feed data into. It currently has 8 active alerts (7 CRITICAL) but its hourly/daily tracker cron jobs are NOT RUNNING — only the reaction engine runs every 15 min.

See `n8n-workflow-management` skill for the n8n integration opportunity.

---

## References\n\n- `references/architecture-decision-2026-08-23.md` — Design decisions for monitor\n- `references/health-check-thresholds.md` — Detailed threshold rationale\n- `references/auto-fix-patterns.md` — Fix patterns and when to apply\n- `references/stale-request-monitoring-blindspot.md` — Aug 28 2026: stale-request + cadence-inflation blind spots in huddle daily cycle\n- `references/msv-production-check-fix-aug30-2026.md` — Aug 30 2026: fix to monitor people.people.msv_date instead of dead gamma_fleet.msv_queue\n- `scripts/setup_sbos_monitor.sh` — Installation script